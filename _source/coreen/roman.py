"""Romanisation révisée du coréen, avec les principales règles de prononciation :
liaison, ㅎ muet, nasalisation, assimilation du ㄹ."""

INI = ["g", "kk", "n", "d", "tt", "r", "m", "b", "pp", "s", "ss", "", "j", "jj", "ch", "k", "t", "p", "h"]
MED = ["a", "ae", "ya", "yae", "eo", "e", "yeo", "ye", "o", "wa", "wae", "oe", "yo", "u", "wo", "we", "wi", "yu", "eu", "ui", "i"]
# finales : (romanisation en fin de syllabe, consonne qui passe à la syllabe suivante devant ㅇ (index initiale) ou None)
FIN = [("", None), ("k", 0), ("k", 1), ("k", 9), ("n", 2), ("n", 12), ("n", None), ("t", 3), ("l", 5),
       ("k", 0), ("m", 6), ("l", 7), ("l", 9), ("l", 16), ("p", 17), ("l", None), ("m", 6), ("p", 7),
       ("p", 9), ("t", 9), ("t", 10), ("ng", None), ("t", 12), ("t", 14), ("k", 15), ("t", 16), ("p", 17), ("", None)]
# finales composées : ce qui reste en fin de syllabe quand la 2e consonne passe à la suivante
REST = {3: "k", 5: "n", 9: "l", 11: "l", 12: "l", 13: "l", 14: "l", 18: "p"}
JAMO_INI = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
JAMO_MED = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
JAMO_FIN = ["", "ㄱ", "ㄲ", "ㄳ", "ㄴ", "ㄵ", "ㄶ", "ㄷ", "ㄹ", "ㄺ", "ㄻ", "ㄼ", "ㄽ", "ㄾ", "ㄿ", "ㅀ", "ㅁ", "ㅂ", "ㅄ", "ㅅ", "ㅆ", "ㅇ", "ㅈ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ"]

def decompose(ch):
    c = ord(ch) - 0xAC00
    if 0 <= c < 11172:
        return c // 588, (c % 588) // 28, c % 28
    return None

def romanize(text):
    syl = [decompose(ch) for ch in text]
    out = []
    for i, s in enumerate(syl):
        if s is None:
            out.append(text[i]); continue
        ini, med, fin = s
        nxt = syl[i + 1] if i + 1 < len(syl) else None
        prev = syl[i - 1] if i > 0 else None
        # initiale (peut avoir été modifiée par la syllabe précédente)
        r_ini = INI[ini]
        if prev is not None:
            pf = prev[2]
            if ini == 11 and FIN[pf][1] is not None:          # liaison : la finale précédente passe ici
                r_ini = "r" if FIN[pf][1] == 5 else INI[FIN[pf][1]]
            elif ini == 11 and pf in (6, 15):                  # ㄶ ㅀ + ㅇ : ㅎ muet
                r_ini = "n" if pf == 6 else "r"
            elif ini == 5:                                     # ㄹ initial
                if pf in (8, 4):                               # ㄹㄹ, ㄴㄹ -> ll
                    r_ini = "l"
                elif pf != 0:
                    r_ini = "n"
            elif ini == 18 and pf in (1, 7, 17, 22):           # aspiration k+h, t+h, p+h, j+h
                r_ini = {1: "k", 7: "t", 17: "p", 22: "ch"}[pf]
            elif pf == 27 and ini in (0, 3, 12):               # ㅎ + g/d/j -> k/t/ch
                r_ini = {0: "k", 3: "t", 12: "ch"}[ini]
        # finale
        r_fin = FIN[fin][0]
        if nxt is not None and fin:
            ni = nxt[0]
            if ni == 11:                                       # devant ㅇ
                if FIN[fin][1] is not None:
                    r_fin = REST.get(fin, "")
                elif fin in (6, 15):
                    r_fin = "" if fin == 15 else ""
                elif fin == 27:
                    r_fin = ""
            elif ni in (2, 6):                                 # nasalisation devant ㄴ ㅁ
                r_fin = {"k": "ng", "t": "n", "p": "m"}.get(r_fin, r_fin)
            elif ni == 5:                                      # devant ㄹ
                if fin == 4:
                    r_fin = "l"
                elif r_fin in ("k", "p", "m", "ng"):
                    r_fin = {"k": "ng", "p": "m"}.get(r_fin, r_fin)
            elif ni == 18 and fin in (1, 7, 17, 22):           # aspiration : la finale fusionne avec ㅎ
                r_fin = ""
            elif fin == 27 and ni in (0, 3, 12):
                r_fin = ""
        if fin == 6 and nxt is not None and nxt[0] in (0, 3, 12):
            r_fin = "n"
        out.append(r_ini + MED[med] + r_fin)
    return "".join(out)

if __name__ == "__main__":
    tests = {"안녕하세요": "annyeonghaseyo", "감사합니다": "gamsahamnida", "한국어": "hangugeo",
             "맛있어요": "masisseoyo", "신라": "silla", "국물": "gungmul", "좋아요": "joayo",
             "서울": "seoul", "김치": "gimchi", "떡볶이": "tteokbokki", "불고기": "bulgogi",
             "괜찮아요": "gwaenchanayo", "십만": "simman", "종로": "jongno", "백마": "baengma",
             "축하해요": "chukahaeyo", "읽어요": "ilgeoyo", "앉아요": "anjayo", "독립": "dongnip"}
    bad = {k: (romanize(k), v) for k, v in tests.items() if romanize(k) != v}
    print("OK" if not bad else bad)
