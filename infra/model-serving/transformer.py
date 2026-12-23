"""The detection predictor's transformer checks. AI-8.5.1, AI-8.1.1, AI-8.1.2, AI-8.6.1,
and AI-8.6.3.

The transformer sits in front of each detection predictor in KServe and runs these
functions on every request, under the contract in contracts.yaml for the model version
it serves:

    problems = check_request(body, contract)       refuse with the reasons if any
    image = decode(...)                            the certified preprocessing
    problems = check_tensor(shape, dtype, lo, hi, contract)
    detections = predict(...)
    body, headers = shape_response(detections, gray_9x8, detail, version, contract, mark)
    problems = check_response(body, width, height, detail, contract)
                                                   refuse with the safe default if any

The KServe Model subclass that calls them is a thin wrapper in the model's serving
repository. Image decoding and the model stay there, so these checks need only the
standard library and are tested here.

A refused request is never coerced into one that passes. The transformer does not resize
an image outside the contract's dimensions, pad a short tensor, or clip values out of
range. It refuses the request, and the reason is written as a security event
(input-rejected) through the shared logging library.

The response is checked the same way before it leaves the transformer or is stored. A
response that breaks the output contract is refused with the safe default outputs.yaml
names, a refusal rather than an empty list, since an empty list would read as nothing
found. The reason is written as a security event (schema-violation). Each body also
carries the AI participation attribute (tools/ai/participation.yaml), so a stored
detection keeps it.
"""
import base64, binascii, struct

PNG = b'\x89PNG\r\n\x1a\n'
# JPEG start-of-frame markers that carry the image size, every one but DHT, JPG, and DAC.
SOF = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def image_header(data):
    """The format, width, height, channels, and bit depth an encoded image declares.
    Raises ValueError for anything that is not a well-formed PNG or JPEG header."""
    if data.startswith(PNG):
        if len(data) < 33 or data[12:16] != b'IHDR':
            raise ValueError('the PNG has no image header')
        w, h, depth, colour = struct.unpack('>IIBB', data[16:26])
        channels = {0: 1, 2: 3, 3: 3, 4: 2, 6: 4}.get(colour)
        if channels is None:
            raise ValueError(f'PNG colour type {colour} is not defined')
        return 'png', w, h, channels, depth
    if data[:2] == b'\xff\xd8':
        i = 2
        while i + 4 <= len(data):
            if data[i] != 0xFF:
                raise ValueError('the JPEG segment stream is malformed')
            marker = data[i + 1]
            length = struct.unpack('>H', data[i + 2:i + 4])[0]
            if marker in SOF:
                if i + 10 > len(data):
                    break
                depth, h, w, channels = struct.unpack('>BHHB', data[i + 4:i + 10])
                return 'jpeg', w, h, channels, depth
            if length < 2:
                raise ValueError('the JPEG segment stream is malformed')
            i += 2 + length
        raise ValueError('the JPEG has no frame header')
    raise ValueError('the payload is neither a PNG nor a JPEG')


def check_request(body, contract):
    """Why one inference request breaks the model's input contract, or an empty list."""
    spec = contract['input']
    try:
        inp = body['inputs']
        if not isinstance(inp, list) or len(inp) != 1:
            return ['the request carries exactly one image']
        t = inp[0]
        declared = t['parameters']['content_type']
        encoded = t['data'][0]
        if t.get('datatype') != 'BYTES' or t.get('shape') != [1] or t.get('name') != 'image':
            return ['the image input is a BYTES tensor named image, of shape [1]']
    except (KeyError, IndexError, TypeError):
        return ['the request does not follow the inference protocol the contract names']
    if declared not in spec['formats']:
        return [f'{declared} is not a format the contract admits']
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError, TypeError):
        return ['the image is not valid base64']
    try:
        fmt, w, h, channels, depth = image_header(raw)
    except ValueError as e:
        return [str(e)]
    out = []
    if fmt != spec['formats'][declared]:
        out.append(f'the payload is a {fmt}, not the {declared} it declares')
    if not spec['width']['min'] <= w <= spec['width']['max'] or not spec['height']['min'] <= h <= spec['height']['max']:
        out.append(f'{w} by {h} is outside the contract, which the transformer will not resize to fit')
    if channels not in spec['channels']:
        out.append(f'{channels} channels is not a layout the contract admits')
    if depth != spec['bit_depth']:
        out.append(f'bit depth {depth} is not the contract\'s {spec["bit_depth"]}')
    return out


def check_tensor(shape, dtype, lo, hi, contract):
    """Why the preprocessed tensor breaks the contract, or an empty list. The model sees no
    tensor this refuses, so a fault in preprocessing cannot reach it."""
    spec, t = contract['input'], contract['input']['tensor']
    out = []
    if dtype != t['dtype']:
        out.append(f'the tensor is {dtype}, not {t["dtype"]}')
    if len(shape) != 4 or shape[0] != 1 or shape[1] not in spec['channels']:
        out.append(f'shape {list(shape)} is not one {t["layout"]} image')
    elif not (spec['height']['min'] <= shape[2] <= spec['height']['max'] and spec['width']['min'] <= shape[3] <= spec['width']['max']):
        out.append(f'shape {list(shape)} is outside the contract dimensions')
    if lo < t['min'] or hi > t['max']:
        out.append(f'values from {lo} to {hi} fall outside {t["min"]} to {t["max"]}')
    return out


def difference_hash(gray_9x8):
    """The 64-bit difference hash of a 9 by 8 grayscale thumbnail, one row per list."""
    if len(gray_9x8) != 8 or any(len(r) != 9 for r in gray_9x8):
        raise ValueError('the thumbnail is 8 rows of 9 pixels')
    bits = 0
    for row in gray_9x8:
        for a, b in zip(row, row[1:]):
            bits = (bits << 1) | (1 if b > a else 0)
    return bits


def cell(gray_9x8, contract):
    """The input's coarse cell, as hexadecimal. Near-identical inputs share one."""
    n = contract['extraction']['cell_bits']
    return format(difference_hash(gray_9x8) >> (64 - n), f'0{n // 4}x')


def on_boundary(detections, contract):
    """True when any detection sits within the margin of the threshold, or its top two
    classes sit within the margin of each other."""
    m, thr = contract['extraction']['boundary_margin'], contract['output']['detection_threshold']
    for d in detections:
        scores = sorted(d['class_scores'].values(), reverse=True)
        if abs(scores[0] - thr) < m or (len(scores) > 1 and scores[0] - scores[1] < m):
            return True
    return False


def shape_response(detections, gray_9x8, detail, version, contract, mark=None):
    """The response body and the headers the gateway reads. Full detail carries each label,
    box, and rounded score, and reduced detail drops the score and rounds the box to whole
    pixels. Any level the gateway did not name is treated as reduced."""
    out_spec = contract['output']
    kept = [d for d in detections if max(d['class_scores'].values()) >= out_spec['detection_threshold']]
    kept = sorted(kept, key=lambda d: -max(d['class_scores'].values()))[:out_spec['max_detections']]
    body = []
    for d in kept:
        label = max(d['class_scores'], key=d['class_scores'].get)
        if label not in out_spec['labels']:
            continue
        if detail == 'full':
            body.append({'label': label, 'box': [round(v, 1) for v in d['box']],
                         'score': round(d['class_scores'][label], out_spec['score_places'])})
        else:
            body.append({'label': label, 'box': [int(round(v)) for v in d['box']]})
    headers = {
        'X-Kestrel-Input-Cell': cell(gray_9x8, contract),
        'X-Kestrel-Boundary': '1' if on_boundary(detections, contract) else '0',
        'X-Kestrel-Model-Version': version,
    }
    out = {'detections': body}
    if mark:
        out['ai_participation'] = mark
    return out, headers


def check_response(body, width, height, detail, contract):
    """Why a shaped response breaks the model's output contract, or an empty list. AI-8.6.1.
    Every detection names a contract label and a box inside the image, at most the
    contract's count. A full-detail detection carries a score from the threshold to 1 at
    the contract's places, and a reduced one carries none."""
    spec = contract['output']
    dets = body.get('detections') if isinstance(body, dict) else None
    if not isinstance(dets, list):
        return ['the response carries no detection list']
    out = []
    if len(dets) > spec['max_detections']:
        out.append(f"{len(dets)} detections, over the contract's {spec['max_detections']}")
    for i, d in enumerate(dets):
        if d.get('label') not in spec['labels']:
            out.append(f"detection {i}: label {d.get('label')} is not in the contract")
        box = d.get('box')
        if not (isinstance(box, list) and len(box) == 4 and all(isinstance(v, (int, float)) for v in box)):
            out.append(f'detection {i}: the box is not four numbers')
        elif not (0 <= box[0] < box[2] <= width and 0 <= box[1] < box[3] <= height):
            out.append(f'detection {i}: the box {box} is not inside the {width} by {height} image')
        score = d.get('score')
        if detail == 'full':
            if not isinstance(score, (int, float)) or not spec['detection_threshold'] <= score <= 1 or round(score, spec['score_places']) != score:
                out.append(f'detection {i}: the score {score} is outside the threshold to 1, or carries more places than the contract')
        elif score is not None:
            out.append(f'detection {i}: a reduced response carries no score')
    return out
