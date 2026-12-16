"""HTML media attributes shared by note import and site validation."""
import re

MEDIA = {
    'img': {'src', 'srcset'},
    'video': {'src', 'poster'},
    'audio': {'src'},
    'source': {'src', 'srcset'},
    'track': {'src'},
    'a': {'href'},
}


def urls(attr, value):
    """Yield URL spans without touching srcset descriptors or data URL commas."""
    if attr != 'srcset':
        if value.strip():
            yield 0, len(value)
        return
    pos = 0
    while pos < len(value):
        match = re.search(r'[^,\s]\S*', value[pos:])
        if not match:
            break
        start, pos = pos + match.start(), pos + match.end()
        end = pos - len(match[0]) + len(match[0].rstrip(','))
        yield start, end
        if end == pos:
            comma = value.find(',', pos)
            if comma < 0:
                break
            pos = comma + 1
