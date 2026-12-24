"""One completion through the AI gateway for the coding agent's security tasks. AP-2.1.2
and AP-2.10.3, under ASP Sections 3 and 4.

The code security assistant and the adversarial analysis assistant are tasks of the
coding agent service, not new agents. Each sends one chat completion to the gateway's
foundation chat API under the service's own workload identity, the gateway principal
coding-agent, the same principal and endpoint config.toml names. The service's token
broker supplies the bearer token, so this module never holds a key. The user header
carries the developer's or reviewer's object ID from their own validated sign-in, and
the gateway writes the caller header itself. A task with no completion fails closed: the
caller shows the person the fallback, never a partial answer.
"""
import json, os, tomllib, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROMPTS = os.path.join(ROOT, 'infra', 'prompts')


def endpoint():
    """The chat endpoint and API version config.toml sends the agent's own calls to."""
    llm = tomllib.load(open(os.path.join(HERE, 'config.toml'), 'rb'))['llm']
    return f"{llm['base_url']}/completions?api-version={llm['api_version']}"


def system_prompt(name):
    return open(os.path.join(PROMPTS, name), encoding='utf-8').read()


def post(url, body, headers, timeout=60):
    req = urllib.request.Request(url, json.dumps(body).encode(), dict(headers, **{'Content-Type': 'application/json'}))
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


class Unavailable(Exception):
    """No usable completion came back, so the person falls back to the manual procedure."""


def complete(prompt, data, user, token, transport=post, url=None):
    """The model's answer to one untrusted payload, under one system prompt."""
    body = {'messages': [{'role': 'system', 'content': system_prompt(prompt)}, {'role': 'user', 'content': data}],
            'temperature': 0}
    headers = {'Authorization': f'Bearer {token()}', 'X-Kestrel-User': user}
    try:
        out = transport(url or endpoint(), body, headers)
        return out['choices'][0]['message']['content']
    except Exception as e:  # any gateway refusal, timeout, or malformed answer
        raise Unavailable(str(e)) from e
