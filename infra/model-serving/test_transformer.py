"""Prove the detection transformer refuses what its contract does not admit, and shapes
what it returns. AI-8.5.1, AI-8.1.1, and AI-8.1.2.

Each case builds a request or a model result in memory and expects the transformer to
refuse it or to return the expected detail and marks. No image library is needed, since
the transformer reads only the header an image declares.
Run from the repository root: python infra/model-serving/test_transformer.py
"""
import base64, copy, os, struct, sys, zlib

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import transformer as t  # noqa: E402

CONTRACT = yaml.safe_load(open(os.path.join(HERE, 'contracts.yaml'), encoding='utf-8'))['models']['cloud-detection']


def png(w, h, depth=8, colour=2):
    ihdr = struct.pack('>IIBBBBB', w, h, depth, colour, 0, 0, 0)
    return t.PNG + struct.pack('>I', 13) + b'IHDR' + ihdr + struct.pack('>I', zlib.crc32(b'IHDR' + ihdr))


def jpeg(w, h, channels=3, depth=8):
    app0 = b'\xff\xe0' + struct.pack('>H', 16) + b'JFIF\x00' + b'\x00' * 9
    sof = b'\xff\xc0' + struct.pack('>HBHHB', 8 + 3 * channels, depth, h, w, channels) + b'\x00' * (3 * channels)
    return b'\xff\xd8' + app0 + sof


def request(raw, content_type='image/png'):
    return {'inputs': [{'name': 'image', 'datatype': 'BYTES', 'shape': [1], 'data': [base64.b64encode(raw).decode()],
                        'parameters': {'content_type': content_type}}]}


GOOD = request(png(512, 512))
REFUSED = {
    'two images in one request': lambda b: b['inputs'].append(copy.deepcopy(b['inputs'][0])),
    'a format the contract does not admit': lambda b: b['inputs'][0]['parameters'].update(content_type='image/tiff'),
    'a JPEG declared as a PNG': lambda b: b['inputs'][0].update(data=[base64.b64encode(jpeg(512, 512)).decode()]),
    'an image too small to detect on': lambda b: b['inputs'][0].update(data=[base64.b64encode(png(64, 64)).decode()]),
    'an image too large, which is not resized': lambda b: b['inputs'][0].update(data=[base64.b64encode(png(4096, 512)).decode()]),
    'a 16-bit image': lambda b: b['inputs'][0].update(data=[base64.b64encode(png(512, 512, depth=16)).decode()]),
    'an image with an alpha channel': lambda b: b['inputs'][0].update(data=[base64.b64encode(png(512, 512, colour=6)).decode()]),
    'a payload that is not an image': lambda b: b['inputs'][0].update(data=[base64.b64encode(b'MZ\x90\x00' * 20).decode()]),
    'invalid base64': lambda b: b['inputs'][0].update(data=['not base64!']),
    'a truncated PNG header': lambda b: b['inputs'][0].update(data=[base64.b64encode(png(512, 512)[:20]).decode()]),
    'a float tensor in place of the image': lambda b: b['inputs'][0].update(datatype='FP32'),
    'a request in another protocol': lambda b: b.update(inputs={'image': 'x'}),
}
TENSORS = {
    'a padded tensor of the wrong shape': ([1, 3, 2048, 2048], 'float32', 0.0, 1.0),
    'a batch of two': ([2, 3, 512, 512], 'float32', 0.0, 1.0),
    'unnormalized values': ([1, 3, 512, 512], 'float32', 0.0, 255.0),
    'a half-precision tensor': ([1, 3, 512, 512], 'float16', 0.0, 1.0),
}
FLAT = [[10 * c for c in range(9)] for _ in range(8)]
SHIFTED = [[10 * c + 1 for c in range(9)] for _ in range(8)]
OTHER = [[90 - 10 * c for c in range(9)] for _ in range(8)]
CLEAR = [{'box': [10.26, 20.44, 50.1, 80.9], 'class_scores': {'vehicle': 0.91, 'vessel': 0.04}}]
EDGE = [{'box': [10, 20, 50, 80], 'class_scores': {'vehicle': 0.48, 'vessel': 0.46}}]
NEAR_THRESHOLD = [{'box': [10, 20, 50, 80], 'class_scores': {'vehicle': 0.32, 'vessel': 0.01}}]

failures = []
if t.check_request(GOOD, CONTRACT):
    failures.append(f'a good PNG is refused: {t.check_request(GOOD, CONTRACT)}')
if t.check_request(request(jpeg(800, 600), 'image/jpeg'), CONTRACT):
    failures.append('a good JPEG is refused')
for name, edit in REFUSED.items():
    b = copy.deepcopy(GOOD)
    edit(b)
    if not t.check_request(b, CONTRACT):
        failures.append(f'{name}: expected a refusal')
if t.check_tensor([1, 3, 512, 512], 'float32', 0.0, 1.0, CONTRACT):
    failures.append('a good tensor is refused')
for name, args in TENSORS.items():
    if not t.check_tensor(*args, CONTRACT):
        failures.append(f'{name}: expected a refusal')

body, h = t.shape_response(CLEAR, FLAT, 'full', 'v1', CONTRACT)
if body['detections'] != [{'label': 'vehicle', 'box': [10.3, 20.4, 50.1, 80.9], 'score': 0.91}] or h['X-Kestrel-Boundary'] != '0':
    failures.append(f'full detail is wrong: {body} {h}')
body, _ = t.shape_response(CLEAR, FLAT, 'reduced', 'v1', CONTRACT)
if body['detections'] != [{'label': 'vehicle', 'box': [10, 20, 50, 81]}]:
    failures.append(f'reduced detail still carries a score or fractional box: {body}')
body, _ = t.shape_response(CLEAR, FLAT, 'anything-else', 'v1', CONTRACT)
if 'score' in body['detections'][0]:
    failures.append('an unnamed detail level returns scores')
for name, dets in (('two classes within the margin', EDGE), ('a score at the threshold', NEAR_THRESHOLD)):
    if t.shape_response(dets, FLAT, 'full', 'v1', CONTRACT)[1]['X-Kestrel-Boundary'] != '1':
        failures.append(f'{name}: not marked as a boundary response')
if t.cell(FLAT, CONTRACT) != t.cell(SHIFTED, CONTRACT):
    failures.append('a near-identical input falls in another cell')
if t.cell(FLAT, CONTRACT) == t.cell(OTHER, CONTRACT):
    failures.append('an unrelated input shares a cell')
many = [{'box': [i, i, i + 5, i + 5], 'class_scores': {'vehicle': 0.9}} for i in range(150)]
if len(t.shape_response(many, FLAT, 'full', 'v1', CONTRACT)[0]['detections']) != CONTRACT['output']['max_detections']:
    failures.append('more detections returned than the contract allows')

if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'the transformer admits good requests and refuses all {len(REFUSED) + len(TENSORS)} broken ones, and shapes and marks its responses')
