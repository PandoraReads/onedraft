"""Map sentence and clause boundaries onto spoken characters on the cut timeline."""
from dataclasses import dataclass, replace
from difflib import SequenceMatcher
import re
import unicodedata

SOFT = frozenset("，；、,;：:")
HARD = frozenset("。？！.?!")
QUOTES = '“”‘’「」『』"《》'
VERSION = 2


def width(text):
    """Budget in full-width glyphs. Allow for capitals and wide Latin letters."""
    def unit(c):
        if c.isspace():
            return .35
        if unicodedata.combining(c):
            return 0
        if unicodedata.east_asian_width(c) in ("W", "F") or c in "MW@%":
            return 1
        return .42 if c in "Iijl" else .8 if c.isupper() else .62
    return sum(map(unit, text))


def budget(canvas, style, *, readable=True):
    wide = canvas[0] > canvas[1]
    landscape = style.get("landscape") or {} if wide and not style.get("size_custom") else {}
    size = float(landscape.get("size") or style.get("size") or 11.5)
    factor = float(style.get("scale") or 1) * max(1,float((style.get("keywords") or {}).get("scale") or 1))
    available = (164 if wide else 152) / (size * factor)
    return max(1, min(20 if wide else 14, available) if readable else available)


def keywords_for(style, caption):
    """Choose the sentence with the largest overlap, including lines with no emphasis."""
    words = style.get("keyword_list") or []
    ranges = style.get("keyword_ranges") or []
    if not ranges or not words:
        return words
    def overlap(span):
        return min(span[1], caption["end"]) - max(span[0], caption["start"])
    owner = max(ranges, key=overlap)
    return owner[2] if overlap(owner) > 0 else []


def fit(text, canvas, style):
    """A last guard for edited captions and translations which must keep their timing."""
    return min(1, budget(canvas,style,readable=False)/max(1,width(text)))


@dataclass(frozen=True)
class Glyph:
    char: str
    time: float
    space: str = ""
    mark: str = ""


def _glyphs(text, times=None):
    chars = []
    space = ""
    for i,ch in enumerate(text):
        if ch.isspace():
            space = " "
        elif ch in QUOTES:
            continue
        elif ch in SOFT|HARD and not (ch in ",.:" and i and text[i-1].isdigit() and text[i+1:i+2].isdigit()):
            if chars:
                chars[-1] = replace(chars[-1], mark=ch)
        else:
            chars.append(Glyph(ch,times[i] if times is not None else 0,space))
            space = ""
    return chars


def _plain(chars):
    return "".join(g.char.lower()[0] for g in chars)


def _alignment(reference, spoken):
    """One coordinate for each boundary, including replacements such as 3 / 三."""
    src, dst = _plain(reference), _plain(spoken)
    match = SequenceMatcher(None,src,dst,autojunk=False)
    offsets = [0]*(len(reference)+1)
    hits = [0]*len(reference)
    for tag,a,b,c,d in match.get_opcodes():
        if tag=="insert":
            continue
        for i in range(a,b):
            offsets[i] = c + round((i-a)*(d-c)/(b-a))
            hits[i] = int(tag=="equal")
        offsets[b] = d
    return offsets,hits,match.ratio()


def _timed_tokens(tokens):
    entries = [(c,float(t["start"])) for t in tokens for c in t["t"]]
    # Some ASR engines return a token for an entire word or phrase.
    i = 0
    while i<len(entries):
        start = entries[i][1]
        j = i+1
        while j<len(entries) and entries[j][1]<=start:
            j += 1
        end = entries[j][1] if j<len(entries) else start+.3
        for k in range(i,j):
            yield entries[k][0],start+(end-start)*(k-i)/(j-i)
        i = j


def _segment(seg,fixes):
    pairs = list(_timed_tokens(seg.get("tokens",[])))
    raw = "".join(c for c,_ in pairs)
    if not raw:
        return []
    substitutions = {m[0]:m[0].replace(" ","") for m in
                     re.finditer(r"(?<![A-Za-z])[A-Z](?: [A-Z])+(?![A-Za-z])",raw)}
    words = {**substitutions,**fixes}
    keys = sorted((k for k in words if k),key=len,reverse=True)
    chars,times = [],[]
    i = 0
    while i<len(raw):
        word = next((k for k in keys if raw.startswith(k,i)),None)
        count = len(word) if word else 1
        value = words[word] if word else raw[i]
        t0 = pairs[i][1]
        t1 = pairs[i+count][1] if i+count<len(raw) else pairs[-1][1]+.25
        for n,ch in enumerate(value):
            chars.append(ch)
            times.append(t0+(t1-t0)*n/len(value))
        i += count
    result = _glyphs("".join(chars),times)
    if seg.get("text_punct") and result:
        punct = _glyphs(seg["text_punct"])
        offsets,_,ratio = _alignment(punct,result)
        if ratio>=.65:
            for i,c in enumerate(punct,1):
                pos = offsets[i]-1
                if c.mark and pos>=0 and not result[pos].mark:
                    result[pos] = replace(result[pos],mark=c.mark)
    return result


def _retime(prior,spoken):
    """Keep corrected words on legacy previews. Do not import unrelated text."""
    text = " ".join(c.get("text","") for c in prior)
    old = _glyphs(re.sub(r"(?<=[\u3400-\u9fff])\s+(?=[\u3400-\u9fff])", "", text))
    if not old:
        return spoken
    offsets,_,ratio = _alignment(old,spoken)
    if ratio<.82 or abs(len(old)-len(spoken))>max(2,len(spoken)*.10):
        return None
    return [replace(g,time=spoken[min(offsets[i],len(spoken)-1)].time)
            for i,g in enumerate(old)]


def _project(spoken,lines):
    refs = [_glyphs(line["text"]) for line in lines if line.get("text")]
    reference = [g for row in refs for g in row]
    if not reference:
        return spoken
    offsets,hits,_ = _alignment(reference,spoken)
    out = list(spoken)
    a = 0
    for row in refs:
        b = a+len(row)
        start,end = offsets[a],offsets[b]
        # Unread or freely improvised lines keep ASR punctuation and actual words.
        confidence = sum(hits[a:b])/max(1,len(row),end-start)
        if confidence>=.65 and end>start:
            if start and out[start-1].mark not in HARD:
                out[start-1] = replace(out[start-1],mark="。")
            for pos in range(start,end):
                out[pos] = replace(out[pos],mark="")
            for i,g in enumerate(row,a+1):
                pos = offsets[i]-1
                if (g.mark or i==b) and pos>=start:
                    out[pos] = replace(out[pos],mark=g.mark if i<b or g.mark in HARD else "。")
        a = b
    return out


def _text(chunk):
    return "".join(c.space+c.char for c in chunk).strip()


def _split(chunk,limit):
    """Balance lines at word boundaries with a hard width limit, even for unbroken tokens."""
    if width(_text(chunk))<=limit or len(chunk)<2:
        return [chunk]
    import jieba
    plain = "".join(g.char for g in chunk)
    ends = {end for _,_,end in jieba.tokenize(plain)}
    ends.update(i for i,c in enumerate(chunk) if c.space)
    # Choose the fewest readable lines. A mid-word break is a last resort.
    n = len(chunk)
    paths = {n:(0,n)}
    for i in range(n-1,-1,-1):
        used = 0
        choices = []
        for j in range(i+1,n+1):
            g = chunk[j-1]
            used += width(g.char)+(width(g.space) if j>i+1 else 0)
            if used>limit and j>i+1:
                break
            penalty = 0 if j in ends else 10
            if j<n and plain[j] in "的了着吗呢吧啊":
                penalty += 3
            if j<n and (plain[j-1] in "把被给和在要才" or plain[j-1:j+2]=="说明白"):
                penalty += 2
            choices.append((paths[j][0]+2+penalty+(1-used/limit)**2,j))
        paths[i] = min(choices)
    result = []
    i = 0
    while i<n:
        j = paths[i][1]
        result.append(chunk[i:j])
        i = j
    return result


def generate(transcript,lines=(),limit=14,fixes=None,prior=()):
    spoken = [c for seg in transcript.get("segments",[]) for c in _segment(seg,fixes or {})]
    if not spoken:
        return []
    if prior:
        spoken = _retime(prior,spoken)
        if spoken is None:
            return None
    spoken = _project(spoken,lines)
    clauses = []
    first = 0
    for i,c in enumerate(spoken):
        pause = i+1<len(spoken) and spoken[i+1].time-c.time>=.8
        if c.mark or pause or i+1==len(spoken):
            part = spoken[first:i+1]
            if pause:
                part = [*part[:-1],replace(c,mark=c.mark if c.mark in HARD else "。")]
            if (clauses and clauses[-1][-1].mark not in HARD and
                    min(len(clauses[-1]),len(part))<=3 and width(_text(clauses[-1]+part))<=limit):
                clauses[-1] = clauses[-1]+part
            else:
                clauses.append(part)
            first = i+1
    chunks = []
    for part in clauses:
        tail = part[-1].mark if part[-1].mark in "？！?!" else ""
        chunks.extend(_split(part,max(1,limit-width(tail))))
    captions = []
    for i,part in enumerate(chunks):
        text = _text(part)
        if part[-1].mark in "？！?!":
            text += part[-1].mark
        start = round(part[0].time,2)
        end = max(start+.6,part[-1].time+.3)
        if i+1<len(chunks):
            nxt = chunks[i+1][0].time
            if end+.5>=nxt:
                end = nxt
        if round(end,2)>start:
            captions.append({"start":start,"end":round(end,2),"text":text})
    return captions
