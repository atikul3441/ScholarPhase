"""Site-wide ScholarPhase translation endpoint (Google Cloud / LibreTranslate).

Reads provider settings from environment, never from a browser request. Incoming
text only; no HTML is returned or interpreted by the frontend. Translated output
is cached but scholarship facts in the database are not modified.
"""
import hashlib
import html
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from django.core.cache import cache
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_http_methods

LANGUAGES = {
    'en', 'bn', 'ar', 'fr', 'de', 'es', 'it', 'pt', 'pt-br', 'nl', 'tr', 'ru', 'zh-hans', 'zh-hant', 'ja', 'ko', 'hi', 'ur', 'th', 'vi', 'id', 'ms', 'sv', 'da', 'nb', 'fi', 'pl', 'hu', 'cs', 'el', 'ro', 'uk', 'he', 'fa', 'sk', 'sw', 'et', 'az', 'bg', 'ca', 'eo', 'eu', 'ga', 'gl', 'ky', 'lt', 'lv', 'sl', 'sq', 'tl'
}


def provider():
    """Choose explicitly configured provider. Never send text to unspecified hosts."""
    url = os.environ.get('SCHOLARPHASE_LIBRETRANSLATE_URL', '').rstrip('/')
    if url:
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme == 'https' or (parsed.scheme == 'http' and parsed.hostname in {'127.0.0.1','localhost','::1'}):
            return ('libretranslate', url + '/translate', os.environ.get('SCHOLARPHASE_LIBRETRANSLATE_KEY', ''))
    key = os.environ.get('SCHOLARPHASE_GOOGLE_TRANSLATE_KEY', '')
    if key:
        return ('google', 'https://translation.googleapis.com/language/translate/v2', key)
    return None


def post_json(url, payload, *, headers=None, timeout=18):
    data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type':'application/json', 'Accept':'application/json', **(headers or {})}, method='POST')
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read(250000)
        return json.loads(raw.decode('utf-8'))


def remote_translate(strings, target, configuration):
    name, url, key = configuration
    if name == 'google':
        target = {'zh-hans':'zh-CN', 'zh-hant':'zh-TW', 'pt-br':'pt', 'nb':'no'}.get(target, target)
        # Standard Google Cloud Translation API v2; key kept only on Django server.
        result = post_json(url + '?key=' + urllib.parse.quote(key, safe=''),
                           {'q': strings, 'source':'en', 'target': target, 'format': 'text'})
        items = result['data']['translations']
        out = [html.unescape(item['translatedText']) for item in items]
    else:
        # LibreTranslate supports q as an array in current versions.
        lang = {'zh-hans':'zh-Hans', 'zh-hant':'zh-Hant', 'pt-br':'pt-BR'}.get(target, target)
        body = {'q': strings, 'source':'en', 'target':lang, 'format':'text'}
        if key:
            body['api_key'] = key
        result = post_json(url, body)
        output = result.get('translatedText')
        out = output if isinstance(output, list) else [output]
    if len(out) != len(strings) or any(not isinstance(x, str) for x in out):
        raise ValueError('Translation provider returned incomplete results')
    return out


@ensure_csrf_cookie
@csrf_protect
@require_http_methods(['GET', 'POST'])
def translate_view(request):
    config = provider()
    if request.method == 'GET':
        return JsonResponse({'configured': bool(config), 'provider':config[0] if config else None, 'count':len(LANGUAGES)})
    if not config:
        return JsonResponse({'error':'Translation provider is not configured. See README_BANGLA.md.'}, status=503)
    if len(request.body) > 32000:
        return JsonResponse({'error':'Translation request too large'}, status=413)
    try:
        body = json.loads(request.body)
    except (ValueError, TypeError):
        return JsonResponse({'error':'Invalid JSON'}, status=400)
    target = str(body.get('target','')).lower()
    if target == 'no':
        target = 'nb'
    strings = body.get('texts')
    if target not in LANGUAGES or target == 'en':
        return JsonResponse({'error':'Unsupported target language'}, status=400)
    if not isinstance(strings, list) or not (1 <= len(strings) <= 22):
        return JsonResponse({'error':'Use 1–22 text strings'}, status=400)
    if any(not isinstance(x,str) or not (1<=len(x)<=900) for x in strings):
        return JsonResponse({'error':'Invalid text size'}, status=400)
    # Lightweight rate-limit for authenticated and guest users. Configurable
    # reverse-proxy limits are recommended in actual public deployments.
    actor = str(request.user.pk) if request.user.is_authenticated else request.META.get('REMOTE_ADDR', 'guest')
    limit_key = 'sp-i18n-rate:' + hashlib.sha256(actor.encode()).hexdigest()
    cache.add(limit_key, 0, timeout=60)
    try:
        count = cache.incr(limit_key)
    except ValueError:
        cache.set(limit_key, 1, timeout=60)
        count = 1
    if count > 75:
        return JsonResponse({'error':'Translation rate limit reached. Try again soon.'},status=429)
    ident = config[0] + '|' + config[1] + '|' + target
    keys = ['sp-trans-v3-en:' + hashlib.sha256((ident+'|'+s).encode()).hexdigest() for s in strings]
    answers = [cache.get(k) for k in keys]
    missing = [i for i,v in enumerate(answers) if v is None]
    if missing:
        try:
            result = remote_translate([strings[i] for i in missing], target, config)
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError, KeyError, TypeError) as exc:
            # Do not leak provider API keys or private response bodies.
            return JsonResponse({'error':'Translation service unavailable or language unsupported.'},status=502)
        for i,translated in zip(missing,result):
            answers[i] = translated
            cache.set(keys[i], translated, 60*60*24*14)
    return JsonResponse({'translations':answers})
