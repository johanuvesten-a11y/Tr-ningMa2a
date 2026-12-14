import html
import math
import re
import streamlit as st
from sympy import (
    Add, Float, Integer, Mul, Poly, Pow, Rational, Symbol,
    evaluate, expand, factor_list, fraction, parse_expr,
    simplify, symbols, together
)
from sympy.parsing.sympy_parser import (
    standard_transformations,
    implicit_multiplication_application
)
from models import Uppgift


ENHET_REGEX = (
    r'(cm²|dm²|mm²|m²|cm\^2|dm\^2|mm\^2|m\^2|timmar|grader|poäng|'
    r'l\.e\.|a\.e\.|v\.e\.|tim|min|sek|cm|mm|dm|kg|kr|st|år|m|g|s|p|°|%)$'
)


def formatera_polynom(termer):
    """Formaterar en lista av (koefficient, variabel_str) till fint polynom."""
    res = ""
    for koeff, var in termer:
        if koeff == 0:
            continue
        if var == "":
            term_str = str(abs(koeff))
        else:
            term_str = var if abs(koeff) == 1 else f"{abs(koeff)}{var}"
        if res == "":
            res = f"-{term_str}" if koeff < 0 else term_str
        else:
            res += f" - {term_str}" if koeff < 0 else f" + {term_str}"
    return res if res != "" else "0"


def _normalisera_matte_tecken(s: str) -> str:
    """Ersätter typografiska minus-, multiplikations- och exponenttecken."""
    s = str(s).replace("\xa0", " ")
    s = s.replace("−", "-").replace("–", "-").replace("—", "-")
    s = s.replace("·", "*").replace("×", "*").replace("⋅", "*")
    superscripts = str.maketrans({
        "⁰": "^0", "¹": "^1", "²": "^2", "³": "^3", "⁴": "^4",
        "⁵": "^5", "⁶": "^6", "⁷": "^7", "⁸": "^8", "⁹": "^9",
    })
    return s.translate(superscripts)


def _rensa_enhet(s: str) -> str:
    s = _normalisera_matte_tecken(s).replace(" ", "")
    s = re.sub(ENHET_REGEX, '', s, flags=re.IGNORECASE)
    return s


def _tolka_tal(s: str) -> float:
    """Tolkar decimaltal, heltal (även med tusentalsmellanslag) och bråk (t.ex. 3/2). Avvisar blandade bråk."""
    s_raw = _normalisera_matte_tecken(s).strip()
    s_utan_enhet = re.sub(
        r'\s*' + ENHET_REGEX,
        '',
        s_raw,
        flags=re.IGNORECASE
    ).strip()
    if re.search(r'\d\s+\d+\s*/\s*\d+', s_utan_enhet):
        raise ValueError("Blandad form (t.ex. 1 1/2) stöds inte; använd bråkform (3/2) eller decimaltal (1,5)")
    s_clean = s_utan_enhet.replace(" ", "").replace(",", ".")
    if not s_clean or len(s_clean) > 40:
        raise ValueError("Ogiltigt tal")
    if re.fullmatch(r'[+-]?\d+/\d+', s_clean):
        talj, namn = s_clean.split("/")
        namn_int = int(namn)
        if namn_int == 0:
            raise ValueError("Division med noll")
        val = int(talj) / namn_int
    else:
        val = float(s_clean)
    if not math.isfinite(val):
        raise ValueError("Icke-ändligt tal")
    return val


def _forbered_matte_strang(s: str) -> str:
    """Normaliserar elevens inmatning och tolkar 1/2x som (1/2)*x."""
    s_clean = _normalisera_matte_tecken(s).replace(",", ".").replace(" ", "").replace("^", "**")
    s_clean = re.sub(r'(?<![\w\)])(\d+/\d+)([a-zA-Z\(])', r'(\1)*\2', s_clean)
    return s_clean


def _saker_parse_expr(expr_str: str, eval_expr: bool = True):
    """Parsar matematiska uttryck säkert med skydd mot tunga exponenter och okända symboler."""
    if not expr_str or len(expr_str) > 120:
        raise ValueError("Uttrycket är tomt eller för långt")
    if not re.fullmatch(r'[0-9a-zA-Z+\-*/().\s]+', expr_str):
        raise ValueError("Otillåtna tecken i uttrycket")
    if re.search(r'\*\*[^+\-*/()]*\*\*', expr_str):
        raise ValueError("Nästlade exponenter tillåts inte")
    for match in re.finditer(r'\*\*\s*\(?\s*[+-]?\s*(\d+)', expr_str):
        if int(match.group(1)) > 100:
            raise ValueError("För stor exponent")
    tillatna_vars = {name: symbols(name) for name in ['x', 'y', 'z', 'a', 'b', 'c', 'k', 'm', 'n', 't']}
    safe_globals = {'Integer': Integer, 'Float': Float, 'Rational': Rational, 'Symbol': Symbol}
    transformations = standard_transformations + (implicit_multiplication_application,)
    if eval_expr:
        expr = parse_expr(
            expr_str,
            local_dict=tillatna_vars,
            global_dict=safe_globals,
            transformations=transformations
        )
    else:
        with evaluate(False):
            expr = parse_expr(
                expr_str,
                local_dict=tillatna_vars,
                global_dict=safe_globals,
                transformations=transformations
            )
    if not expr.free_symbols.issubset(set(tillatna_vars.values())):
        raise ValueError("Otillåten variabel")
    return expr


def _ar_forenklat_uttryck(raw_expr, krav_inga_parenteser: bool) -> bool:
    """Kontrollerar att ett uttryck (parsat utan automatisk utvärdering) är färdigförenklat."""
    def check_node(node):
        if isinstance(node, Add):
            eval_node = expand(Add(*[a.doit() for a in node.args]))
            n_raw = len(node.args)
            n_eval = len(eval_node.args) if isinstance(eval_node, Add) else (0 if eval_node == 0 else 1)
            if n_eval < n_raw:
                return False
        elif isinstance(node, Mul):
            baser = []
            num_factors = []
            for arg in node.args:
                if arg.is_Number:
                    if arg != -1:
                        num_factors.append(arg)
                elif isinstance(arg, Pow):
                    base, exp = arg.args
                    if base.is_Number:
                        if exp != -1:
                            return False
                        num_factors.append(arg)
                    elif isinstance(base, Symbol):
                        baser.append(base)
                    elif isinstance(base, Pow) and exp == -1 and isinstance(base.args[0], Symbol):
                        baser.append(base.args[0])
                    elif isinstance(base, Mul) and exp == -1:
                        for sub in base.args:
                            if isinstance(sub, Symbol):
                                baser.append(sub)
                            elif isinstance(sub, Pow) and isinstance(sub.args[0], Symbol):
                                baser.append(sub.args[0])
                elif isinstance(arg, Symbol):
                    baser.append(arg)
                elif krav_inga_parenteser and isinstance(arg, Add):
                    return False
            if len(baser) != len(set(baser)):
                return False
            if len(num_factors) >= 2:
                pos_nums = [a for a in num_factors if a.is_Number]
                inv_nums = [a.args[0] for a in num_factors if isinstance(a, Pow) and a.args[1] == -1]
                if len(num_factors) == 2 and len(pos_nums) == 1 and len(inv_nums) == 1:
                    if pos_nums[0].is_Integer and inv_nums[0].is_Integer:
                        if math.gcd(int(pos_nums[0]), int(inv_nums[0])) != 1 or int(inv_nums[0]) == 1:
                            return False
                    else:
                        return False
                else:
                    return False
        elif isinstance(node, Pow):
            base, exp = node.args
            if base.is_Number and exp != -1:
                return False
            if isinstance(base, Pow) and exp != -1:
                return False
            if exp == 0 or exp == 1:
                return False
            if krav_inga_parenteser and isinstance(base, Add):
                return False
            if krav_inga_parenteser and isinstance(base, Mul) and exp != -1:
                return False
        for arg in node.args:
            if not check_node(arg):
                return False
        return True

    return check_node(raw_expr)


def check_faktoriserad(svar_str: str, ratt_str: str) -> str:
    """Kontrollerar att svaret är algebraiskt lika och färdigfaktoriserat."""
    svar_clean = _forbered_matte_strang(svar_str)
    ratt_clean = _forbered_matte_strang(ratt_str)
    try:
        expr_elev = _saker_parse_expr(svar_clean, eval_expr=True)
        raw_elev = _saker_parse_expr(svar_clean, eval_expr=False)
        expr_facit = _saker_parse_expr(ratt_clean, eval_expr=True)
    except Exception:
        return 'format'
    if simplify(expr_elev - expr_facit) != 0:
        return 'fel'

    def extrahera_faktorer(node):
        if isinstance(node, Mul):
            faktorer = []
            for a in node.args:
                faktorer.extend(extrahera_faktorer(a))
            return faktorer
        if isinstance(node, Pow) and node.args[1].is_Integer and int(node.args[1]) > 1:
            return [node.args[0]] * int(node.args[1])
        return [node]

    try:
        elev_faktorer = extrahera_faktorer(raw_elev)
        elev_poly_faktorer = [f for f in elev_faktorer if f.free_symbols]
        _, facit_faktorer_mult = factor_list(expr_facit)
        antal_facit_poly = sum(mult for _, mult in facit_faktorer_mult)

        if len(elev_poly_faktorer) < antal_facit_poly:
            return 'ej_faktoriserad'

        for f in elev_poly_faktorer:
            f_eval = simplify(f)
            coeff, sub_factors = factor_list(f_eval)
            if abs(coeff) > 1 or sum(m for _, m in sub_factors) > 1:
                return 'ej_faktoriserad'
    except Exception:
        return 'format'

    return 'ratt'


def formatera_facit_text(u: Uppgift) -> str:
    """Formaterar facit snyggt utan rå Python-syntax (* eller **)."""
    if u.svarstyp in ['ekvationssystem', 'punkt']:
        return f"x = {u.ratt_svar[0]:g}, y = {u.ratt_svar[1]:g}".replace('.', ',')
    elif u.svarstyp == 'ordered_float':
        if u.flera_labels and len(u.flera_labels) == len(u.ratt_svar):
            delar = []
            for lbl, val in zip(u.flera_labels, u.ratt_svar):
                ren_lbl = lbl.replace("=", "").strip()
                delar.append(f"{ren_lbl} = {val:g}".replace('.', ','))
            return ", ".join(delar)
        return f"μ = {u.ratt_svar[0]:g}, σ = {u.ratt_svar[1]:g}".replace('.', ',')
    elif u.svarstyp == 'array_float':
        return ' och '.join([f"{a:g}".replace('.', ',') for a in u.ratt_svar])
    elif isinstance(u.ratt_svar, float):
        return f"{u.ratt_svar:g}".replace('.', ',')
    txt = str(u.ratt_svar).strip()
    if u.svarstyp in ['string_math', 'faktoriserad', 'potensform', 'ekvation_linje', 'ekvation_x']:
        txt = txt.replace("**", "^")
        txt = re.sub(r'(\d)\*([a-zA-Z\(])', r'\1\2', txt)
        txt = re.sub(r'\)\*\(', r')(', txt)
        txt = re.sub(r'\s*\+\s*-\s*', ' - ', txt)
        if u.svarstyp == 'ekvation_linje':
            m = re.match(r'^\s*y\s*=\s*(.+)$', txt, flags=re.IGNORECASE)
            if m:
                rhs = m.group(1).strip()
                rhs = re.sub(r'\s*\+\s*0\s*$', '', rhs)
                rhs = re.sub(r'\s*-\s*0\s*$', '', rhs)
                rhs = re.sub(r'^\s*0x\s*\+\s*', '', rhs)
                rhs = re.sub(r'^\s*0x\s*-\s*', '-', rhs)
                if rhs.strip() == '0x':
                    rhs = '0'
                rhs = re.sub(r'(^|(?<=\s))1x\b', 'x', rhs)
                rhs = re.sub(r'(^|(?<=\s))-1x\b', '-x', rhs)
                txt = f"y = {rhs.strip()}"
        txt = re.sub(r'(?<=[a-zA-Z0-9\)])\+(?=[a-zA-Z0-9\(])', ' + ', txt)
        txt = re.sub(r'(?<=[a-zA-Z0-9\)])-(?=[a-zA-Z0-9\(])', ' - ', txt)
        txt = re.sub(r'\s*=\s*', ' = ', txt)
        txt = re.sub(r'\s+', ' ', txt).strip()
    return txt


def ratta_svar(u: Uppgift, input_svar) -> str:
    """Rättningslogik för alla uppgiftstyper."""
    if u.input_typ == 'flera_text':
        if all(str(s).strip() != "" for s in input_svar):
            try:
                anv_svar = [_tolka_tal(s) for s in input_svar]
                ratt_svar_list = [float(x) for x in u.ratt_svar]
                if len(anv_svar) != len(ratt_svar_list):
                    return 'format'
                if u.svarstyp in ['ekvationssystem', 'punkt', 'ordered_float']:
                    return 'ratt' if all(abs(a - r) <= u.tolerans for a, r in zip(anv_svar, ratt_svar_list)) else 'fel'
                else:
                    anv_sorted = sorted(anv_svar)
                    ratt_sorted = sorted(ratt_svar_list)
                    return 'ratt' if all(abs(a - r) <= u.tolerans for a, r in zip(anv_sorted, ratt_sorted)) else 'fel'
            except ValueError:
                return 'format'
        return 'tom'
    elif u.input_typ == 'text':
        svar_str = str(input_svar).strip()
        if not svar_str:
            return 'tom'
        try:
            if u.svarstyp == 'int':
                val = _tolka_tal(svar_str)
                if not val.is_integer():
                    return 'fel'
                return 'ratt' if int(round(val)) == int(u.ratt_svar) else 'fel'
            elif u.svarstyp in ['float', 'procent']:
                val = _tolka_tal(svar_str)
                return 'ratt' if abs(val - float(u.ratt_svar)) <= u.tolerans else 'fel'
            elif u.svarstyp == 'ekvation_x':
                svar_clean = _normalisera_matte_tecken(svar_str).replace(" ", "").replace(",", ".").lower()
                if not svar_clean.startswith("x="):
                    return 'format_saknar_x'
                elev_val = _tolka_tal(svar_clean[2:])
                facit_val = _tolka_tal(_normalisera_matte_tecken(str(u.ratt_svar)).replace(" ", "").lower()[2:])
                return 'ratt' if abs(elev_val - facit_val) <= u.tolerans else 'fel'
            elif u.svarstyp == 'ekvation_linje':
                svar_clean = _normalisera_matte_tecken(svar_str).replace(" ", "").replace(",", ".").lower()
                if not svar_clean.startswith("y="):
                    return 'format_saknar_y'
                x = symbols('x')
                rhs_elev = _saker_parse_expr(_forbered_matte_strang(svar_clean[2:]))
                facit_rhs_str = _forbered_matte_strang(str(u.ratt_svar).replace(" ", "").lower()[2:])
                rhs_facit = _saker_parse_expr(facit_rhs_str)
                if not rhs_elev.free_symbols.issubset({x}):
                    return 'format'
                return 'ratt' if simplify(rhs_elev - rhs_facit) == 0 else 'fel'
            elif u.svarstyp == 'potensform':
                svar_clean = _forbered_matte_strang(svar_str)
                ratt_clean = _forbered_matte_strang(str(u.ratt_svar))
                expr_elev = _saker_parse_expr(svar_clean, eval_expr=True)
                expr_facit = _saker_parse_expr(ratt_clean, eval_expr=True)
                if simplify(expr_elev - expr_facit) != 0:
                    return 'fel'
                raw_elev = _saker_parse_expr(svar_clean, eval_expr=False)
                raw_facit = _saker_parse_expr(ratt_clean, eval_expr=False)
                if not isinstance(raw_elev, Pow) or not isinstance(raw_facit, Pow):
                    return 'ej_forenklad'
                if simplify(raw_elev.args[0] - raw_facit.args[0]) != 0:
                    return 'ej_forenklad'
                if not _ar_forenklat_uttryck(raw_elev.args[1], krav_inga_parenteser=True):
                    return 'ej_forenklad'
                return 'ratt'
            elif u.svarstyp == 'faktoriserad':
                return check_faktoriserad(svar_str, str(u.ratt_svar))
            elif u.svarstyp == 'string_math':
                svar_clean = _forbered_matte_strang(svar_str)
                expr_elev = _saker_parse_expr(svar_clean, eval_expr=True)
                raw_elev = _saker_parse_expr(svar_clean, eval_expr=False)
                ratt_str = _forbered_matte_strang(str(u.ratt_svar))
                expr_facit = _saker_parse_expr(ratt_str, eval_expr=True)
                if simplify(expr_elev - expr_facit) != 0:
                    return 'fel'
                if u.krav_inga_parenteser:
                    s_kontroll = re.sub(r'\*\*\(\s*-\s*\d+\s*\)', '', svar_clean)
                    # Tillåt grupperingsparentes runt ett ensamt monom i nämnaren, t.ex. 1/(x^2) eller 1/(2x^3)
                    s_kontroll = re.sub(r'/\(\s*(\d*\*?[a-zA-Z](?:\*\*\d+)?|\d+)\s*\)', r'/\1', s_kontroll)
                    if '(' in s_kontroll or ')' in s_kontroll:
                        return 'ej_forenklad'
                if not _ar_forenklat_uttryck(raw_elev, krav_inga_parenteser=u.krav_inga_parenteser):
                    return 'ej_forenklad'
                _, den_e = fraction(together(expr_elev))
                _, den_f = fraction(together(expr_facit))
                for sym in expr_facit.free_symbols.union(expr_elev.free_symbols):
                    deg_e = Poly(den_e, sym).degree() if sym in den_e.free_symbols else 0
                    deg_f = Poly(den_f, sym).degree() if sym in den_f.free_symbols else 0
                    if deg_e > deg_f:
                        return 'ej_forenklad'
                return 'ratt'
            elif u.svarstyp == 'string':
                return 'ratt' if svar_str.lower() == str(u.ratt_svar).strip().lower() else 'fel'
        except Exception:
            return 'format'
    elif u.input_typ in ['radio', 'selectbox']:
        if input_svar and input_svar != 'Välj svar...':
            return 'ratt' if str(input_svar).strip() == str(u.ratt_svar).strip() else 'fel'
        return 'tom'
    return 'fel'


def formatera_html_matte(text: str) -> str:
    """Formaterar både $...$-uttryck och enkla potenser/index (t.ex. x^2, x_1) till säker HTML."""
    if not text:
        return text
    text = html.escape(str(text), quote=False)

    def formatera_del(m: str) -> str:
        ersattningar = [
            (r'\\cdot', '·'),
            (r'\\times', '×'),
            (r'\\pm', '±'),
            (r'\\leq|\\le', '≤'),
            (r'\\geq|\\ge', '≥'),
            (r'\\neq', '≠'),
            (r'\\approx', '≈'),
            (r'\\mu', 'μ'),
            (r'\\sigma', 'σ'),
            (r'\\pi', 'π'),
            (r'\\sqrt\{([^}]*)\}', r'√(\1)'),
            (r'\\frac\{([^}]*)\}\{([^}]*)\}', r'(\1)/(\2)'),
        ]
        for monster, ers in ersattningar:
            m = re.sub(monster, ers, m)
        m = re.sub(r'\^\{([^}]+)\}', r'<sup>\1</sup>', m)
        m = re.sub(r'\^(-?[a-zA-Z0-9]+)', r'<sup>\1</sup>', m)
        m = re.sub(r'_\{([^}]+)\}', r'<sub>\1</sub>', m)
        m = re.sub(r'_([a-zA-Z0-9]+)', r'<sub>\1</sub>', m)
        return m

    def ersatt_dollar(match):
        m = formatera_del(match.group(1))
        delar = re.split(r'(<[^>]+>)', m)
        for i in range(0, len(delar), 2):
            delar[i] = re.sub(r'\b([a-zA-Z])\b', r'<i>\1</i>', delar[i])
        return "".join(delar)

    text = re.sub(r'\$([^$]+?)\$', ersatt_dollar, text)
    delar = re.split(r'(<[^>]+>)', text)
    for i in range(0, len(delar), 2):
        delar[i] = formatera_del(delar[i])
    return "".join(delar)


def visa_infobox(text: str, style: str):
    colors = {
        'blue': ('#2b7de9', 'rgba(43, 125, 233, 0.12)'),
        'green': ('#28a745', 'rgba(40, 167, 69, 0.12)'),
        'purple': ('#a855f7', 'rgba(168, 85, 247, 0.12)'),
        'pink': ('#e83e8c', 'rgba(232, 62, 140, 0.12)')
    }
    border_color, bg_color = colors.get(style, ('#888888', 'rgba(128, 128, 128, 0.12)'))
    formaterad_text = formatera_html_matte(text)
    st.markdown(
        f"<div style='font-size: 20px; font-weight: bold; color: var(--text-color); margin-top: 20px; "
        f"background-color: {bg_color}; padding: 20px; border-radius: 10px; border-left: 6px solid {border_color};'>"
        f"{formaterad_text}</div>", unsafe_allow_html=True
    )
