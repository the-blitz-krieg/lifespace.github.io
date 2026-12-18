"""Hero illustrations: one window drawn at the four brand hours. Shapes keep the logo's window: headrail, fabric, light below."""
def hedge():
    d, x = ['M96 540V514'], 96
    i = 0
    while x < 544:
        w = 22 + (i * 7) % 11
        h = 12 + (i * 5) % 9
        d.append(f'q{w/2:.0f} -{h} {w} 0')
        x += w
        i += 1
    d.append('V540Z')
    return ' '.join(d)



HALIFAX = """<svg viewBox="0 0 640 540" role="img" aria-labelledby="scn-t scn-d" focusable="false">
<title id="scn-t">An Atlantic Canadian front window, hour by hour</title>
<desc id="scn-d">Illustration of a dark blue clapboard house in Halifax with one tall window and its shade. Choose an hour below to see how the sky, the light and the shade change.</desc>
<defs>
<linearGradient id="k05" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8E9FB1"/><stop offset=".55" stop-color="#D8C2B6"/><stop offset="1" stop-color="#F3E4D8"/></linearGradient>
<linearGradient id="k12" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A9BDCD"/><stop offset="1" stop-color="#EEF3F5"/></linearGradient>
<linearGradient id="k16" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5E7286"/><stop offset=".55" stop-color="#B8906E"/><stop offset="1" stop-color="#D59A4A"/></linearGradient>
<linearGradient id="k21" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1C2834"/><stop offset=".6" stop-color="#2C3E50"/><stop offset="1" stop-color="#6E5139"/></linearGradient>
<radialGradient id="halo"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".85"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
<radialGradient id="glow" cx=".5" cy=".25" r=".85"><stop offset="0" stop-color="#F6D49E"/><stop offset=".55" stop-color="#D59A4A"/><stop offset="1" stop-color="#7A4A1C"/></radialGradient>
<linearGradient id="room" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A4E62"/><stop offset="1" stop-color="#1F2B37"/></linearGradient>
<linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".06"/><stop offset="1" stop-color="#0F1820" stop-opacity=".22"/></linearGradient>
<linearGradient id="warm" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#D59A4A" stop-opacity=".34"/><stop offset=".75" stop-color="#D59A4A" stop-opacity="0"/></linearGradient>
<pattern id="clap" width="16" height="17" patternUnits="userSpaceOnUse"><rect width="16" height="17" fill="#2C3E50"/><rect width="16" height="1.6" fill="#3B5063"/><rect y="14.6" width="16" height="2.4" fill="#22303D"/></pattern>
<pattern id="mesh" width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="2.5" cy="2.5" r=".75" fill="#FFFFFF" fill-opacity=".18"/></pattern>
<clipPath id="gl"><rect x="218" y="246" width="204" height="218"/></clipPath>
</defs>
<g class="st h05"><rect width="640" height="540" fill="url(#k05)"/><circle cx="62" cy="318" r="80" fill="url(#halo)"/><circle cx="62" cy="318" r="24" fill="#FBEFE6"/></g>
<g class="st h12"><rect width="640" height="540" fill="url(#k12)"/><circle cx="566" cy="66" r="64" fill="url(#halo)"/><circle cx="566" cy="66" r="17" fill="#FFFFFF"/><g fill="#FFFFFF" fill-opacity=".78"><ellipse cx="92" cy="98" rx="48" ry="12"/><ellipse cx="124" cy="88" rx="30" ry="14"/><ellipse cx="518" cy="170" rx="42" ry="10"/><ellipse cx="540" cy="162" rx="22" ry="10"/></g></g>
<g class="st h16"><rect width="640" height="540" fill="url(#k16)"/><circle cx="590" cy="300" r="100" fill="url(#halo)" opacity=".6"/><circle cx="590" cy="300" r="27" fill="#F8DDB2"/></g>
<g class="st h21"><rect width="640" height="540" fill="url(#k21)"/><g fill="#ECF0F1"><circle cx="64" cy="58" r="1.4"/><circle cx="148" cy="112" r="1"/><circle cx="212" cy="40" r="1.2"/><circle cx="470" cy="52" r="1.3"/><circle cx="560" cy="120" r="1"/><circle cx="604" cy="36" r="1.2"/><circle cx="36" cy="150" r="1"/></g></g>
<polygon points="110,540 110,200 320,74 530,200 530,540" fill="url(#clap)"/>
<polygon points="110,540 110,200 320,74 530,200 530,540" fill="url(#face)"/>
<polyline points="104,217 320,87 536,217" fill="none" stroke="#0F1820" stroke-opacity=".45" stroke-width="5"/>
<rect x="110" y="205" width="13" height="335" fill="#FBFAF6"/><rect x="517" y="205" width="13" height="335" fill="#FBFAF6"/>
<polyline points="96,208.4 320,74 544,208.4" fill="none" stroke="#FBFAF6" stroke-width="13" stroke-linejoin="miter"/>
<rect x="298" y="122" width="44" height="44" fill="#FBFAF6"/><rect x="304" y="128" width="32" height="32" fill="#1F2B37"/>
<rect class="st h05" x="304" y="128" width="32" height="32" fill="#ECD9CB" fill-opacity=".45"/><rect class="st h12" x="304" y="128" width="32" height="32" fill="#FFFFFF" fill-opacity=".3"/><rect class="st h16" x="304" y="128" width="32" height="32" fill="#D59A4A" fill-opacity=".55"/>
<rect x="319" y="128" width="2" height="32" fill="#FBFAF6"/><rect x="304" y="143" width="32" height="2" fill="#FBFAF6"/>
<rect x="192" y="216" width="256" height="15" fill="#FBFAF6"/>
<rect x="204" y="231" width="232" height="247" fill="#FBFAF6"/>
<rect x="204" y="231" width="232" height="4" fill="#0F1820" fill-opacity=".18"/>
<g clip-path="url(#gl)">
<rect x="218" y="246" width="204" height="218" fill="url(#room)"/>
<rect class="st h16 h21" x="218" y="246" width="204" height="218" fill="url(#glow)"/>
<g class="st h16"><circle cx="300" cy="302" r="40" fill="#FBE3B8" fill-opacity=".35"/><line x1="300" y1="246" x2="300" y2="284" stroke="#22303D" stroke-width="1.5"/><path d="M288 284h24l7 15h-38z" fill="#ECD9CB"/><rect x="356" y="272" width="42" height="30" fill="none" stroke="#7A4A1C" stroke-width="2.5"/></g>
<rect class="fab" x="218" y="258" width="204" height="206"/>
<rect class="fabm" x="218" y="258" width="204" height="206" fill="url(#mesh)"/>
<rect class="trail" x="218" y="258" width="204" height="5" fill="#34495E"/>
<rect class="brail" x="218" y="258" width="204" height="6" fill="#34495E"/>
<rect x="218" y="246" width="204" height="12" fill="#34495E"/><rect x="218" y="256" width="204" height="2" fill="#1F2B37" fill-opacity=".6"/>
<g class="st h05"><rect x="218" y="258" width="5" height="206" fill="#22303D"/><rect x="417" y="258" width="5" height="206" fill="#22303D"/></g>
<g class="st h05 h12"><polygon points="218,246 288,246 218,332" fill="#FFFFFF" fill-opacity=".16"/><polygon points="304,246 322,246 218,374 218,352" fill="#FFFFFF" fill-opacity=".1"/></g>
<polygon class="st h16" points="218,246 262,246 218,300" fill="#FBE3B8" fill-opacity=".16"/>
</g>
<rect x="218" y="350" width="204" height="9" fill="#FBFAF6"/><rect x="218" y="359" width="204" height="2" fill="#0F1820" fill-opacity=".18"/>
<rect x="317.5" y="246" width="5" height="218" fill="#FBFAF6"/>
<g class="st h21" fill="#0F1820" fill-opacity=".3"><rect x="218" y="350" width="204" height="11"/><rect x="317.5" y="246" width="5" height="104"/><rect x="317.5" y="361" width="5" height="103"/></g>
<rect x="188" y="478" width="264" height="12" fill="#FBFAF6"/><rect x="194" y="490" width="252" height="6" fill="#0F1820" fill-opacity=".4"/>
<rect x="110" y="506" width="420" height="34" fill="#34495E"/>
<path d="[[HEDGE]]" fill="#1B2733"/>
<rect y="532" width="640" height="8" fill="#1B2733"/>
<path class="st h05" d="M0 0H640V540H0Z M218 246h204v218H218Z" fill-rule="evenodd" fill="#ECD9CB" fill-opacity=".1"/>
<path class="st h16" d="M0 0H640V540H0Z M218 246h204v218H218Z" fill-rule="evenodd" fill="url(#warm)"/>
<path class="st h21" d="M0 0H640V540H0Z M218 246h204v218H218Z" fill-rule="evenodd" fill="#0F1820" fill-opacity=".3"/>
<ellipse class="st h21" cx="320" cy="500" rx="120" ry="16" fill="#D59A4A" fill-opacity=".22"/>
</svg>""".replace('[[HEDGE]]', hedge())

INDIA = """<svg viewBox="0 0 640 540" role="img" aria-labelledby="scn-t scn-d" focusable="false">
<title id="scn-t">A South Indian window, hour by hour</title>
<desc id="scn-d">Illustration of a white Kerala-style house with a sloping tiled roof, a concrete sunshade over one tall window and coconut palms beside it. Choose an hour below to see how the sky, the light and the blind change.</desc>
<defs>
<linearGradient id="k05" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9AA8B8"/><stop offset=".55" stop-color="#E5C9B6"/><stop offset="1" stop-color="#F5E2CF"/></linearGradient>
<linearGradient id="k12" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C3D0DA"/><stop offset="1" stop-color="#F6F4EE"/></linearGradient>
<linearGradient id="k16" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6D8093"/><stop offset=".5" stop-color="#C99C6E"/><stop offset="1" stop-color="#D59A4A"/></linearGradient>
<linearGradient id="k21" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#18222D"/><stop offset=".65" stop-color="#26364A"/><stop offset="1" stop-color="#34495E"/></linearGradient>
<radialGradient id="halo"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".85"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
<radialGradient id="glow" cx=".5" cy=".25" r=".85"><stop offset="0" stop-color="#F6D49E"/><stop offset=".55" stop-color="#D59A4A"/><stop offset="1" stop-color="#7A4A1C"/></radialGradient>
<linearGradient id="room" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A4E62"/><stop offset="1" stop-color="#1F2B37"/></linearGradient>
<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E6E2D8"/><stop offset=".18" stop-color="#FBFAF6"/><stop offset="1" stop-color="#EFECE4"/></linearGradient>
<linearGradient id="warm" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#D59A4A" stop-opacity=".36"/><stop offset=".75" stop-color="#D59A4A" stop-opacity="0"/></linearGradient>
<pattern id="tiles" width="18" height="12" patternUnits="userSpaceOnUse"><rect width="18" height="12" fill="#9A5F1F"/><rect y="10" width="18" height="2" fill="#7A4A1C"/><rect x="8" width="1.5" height="10" fill="#86521B"/></pattern>
<pattern id="mesh" width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="2.5" cy="2.5" r=".75" fill="#FFFFFF" fill-opacity=".18"/></pattern>
<pattern id="zebra" width="204" height="22" patternUnits="userSpaceOnUse"><rect width="204" height="12" fill="#ECD9CB"/><rect y="12" width="204" height="10" fill="#ECD9CB" fill-opacity=".35"/></pattern>
<pattern id="rain" width="40" height="56" patternUnits="userSpaceOnUse"><path d="M6 0l-5 16M26 22l-5 16M36 4l-5 16M16 36l-5 16" stroke="#BDC3C7" stroke-opacity=".38" stroke-width="1.2"/></pattern>
<clipPath id="gl"><rect x="218" y="246" width="204" height="218"/></clipPath>
</defs>
<g class="st h05"><rect width="640" height="540" fill="url(#k05)"/><circle cx="590" cy="300" r="80" fill="url(#halo)"/><circle cx="590" cy="300" r="24" fill="#FBEFE6"/></g>
<g class="st h12"><rect width="640" height="540" fill="url(#k12)"/><circle cx="480" cy="56" r="72" fill="url(#halo)"/><circle cx="480" cy="56" r="19" fill="#FFFFFF"/></g>
<g class="st h16"><rect width="640" height="540" fill="url(#k16)"/><circle cx="64" cy="312" r="100" fill="url(#halo)" opacity=".6"/><circle cx="64" cy="312" r="27" fill="#F8DDB2"/></g>
<g class="st h21"><rect width="640" height="540" fill="url(#k21)"/></g>
<g fill="#22303D"><path d="M58 540c6-120 26-250 70-360l8 3c-40 110-58 238-62 357z"/><path d="M132 182c-30-22-70-26-104-14 34-4 66 6 92 26zM134 182c-8-38-34-66-66-80 26 22 44 50 52 82zM136 182c18-34 50-56 88-62-34 12-60 34-76 66zM136 184c34-6 70 6 96 30-30-16-62-22-94-18zM132 186c-26 10-44 34-52 62 14-22 34-40 58-50z"/><path d="M584 540c-4-90-18-178-48-262l7-3c32 86 46 176 50 265z"/><path d="M538 280c-24-16-56-18-82-6 26-2 52 6 72 22zM540 280c-4-30-24-52-50-64 20 18 34 40 40 66zM542 280c14-26 40-44 70-48-26 10-48 28-60 52zM542 282c26-4 54 6 74 24-24-12-48-16-72-14z"/></g>
<rect x="110" y="232" width="420" height="308" fill="url(#wall)"/>
<rect x="110" y="232" width="420" height="16" fill="#0F1820" fill-opacity=".16"/>
<polygon points="70,244 188,150 452,150 570,244" fill="url(#tiles)"/>
<polygon points="188,150 452,150 470,164 170,164" fill="#7A4A1C" fill-opacity=".5"/>
<rect x="66" y="242" width="508" height="9" fill="#5E3A16"/>
<rect class="st h05" x="304" y="182" width="32" height="32" fill="#ECD9CB" fill-opacity=".4"/>
<rect x="296" y="174" width="48" height="48" fill="#7A4A1C"/><rect x="302" y="180" width="36" height="36" fill="#1F2B37"/><rect x="319" y="180" width="2" height="36" fill="#7A4A1C"/><rect x="302" y="197" width="36" height="2" fill="#7A4A1C"/>
<rect x="190" y="212" width="260" height="12" fill="#ECF0F1"/><rect x="196" y="224" width="248" height="8" fill="#0F1820" fill-opacity=".22"/>
<rect x="204" y="232" width="232" height="246" fill="#7A4A1C"/>
<rect x="210" y="238" width="220" height="234" fill="#9A5F1F"/>
<g clip-path="url(#gl)">
<rect x="218" y="246" width="204" height="218" fill="url(#room)"/>
<rect class="st h16 h21" x="218" y="246" width="204" height="218" fill="url(#glow)"/>
<g class="st h12"><rect x="250" y="400" width="64" height="40" fill="#22303D" fill-opacity=".5"/><rect x="330" y="380" width="56" height="60" fill="#22303D" fill-opacity=".4"/></g>
<rect class="fab" x="218" y="258" width="204" height="206"/>
<rect class="fabm" x="218" y="258" width="204" height="206" fill="url(#mesh)"/>
<rect class="fabz" x="218" y="258" width="204" height="206" fill="url(#zebra)"/>
<rect class="trail" x="218" y="258" width="204" height="5" fill="#34495E"/>
<rect class="brail" x="218" y="258" width="204" height="6" fill="#34495E"/>
<rect x="218" y="246" width="204" height="12" fill="#34495E"/><rect x="218" y="256" width="204" height="2" fill="#1F2B37" fill-opacity=".6"/>
<g class="st h05"><rect x="218" y="258" width="5" height="206" fill="#22303D"/><rect x="417" y="258" width="5" height="206" fill="#22303D"/></g>
<g class="st h05 h12"><polygon points="218,246 288,246 218,332" fill="#FFFFFF" fill-opacity=".16"/><polygon points="304,246 322,246 218,374 218,352" fill="#FFFFFF" fill-opacity=".1"/></g>
<polygon class="st h16" points="422,246 380,246 422,300" fill="#FBE3B8" fill-opacity=".18"/>
</g>
<rect x="317" y="246" width="6" height="218" fill="#9A5F1F"/>
<g class="st h21" fill="#0F1820" fill-opacity=".3"><rect x="317" y="246" width="6" height="218"/></g>
<rect x="196" y="478" width="248" height="12" fill="#ECF0F1"/><rect x="202" y="490" width="236" height="6" fill="#0F1820" fill-opacity=".25"/>
<rect x="110" y="512" width="420" height="28" fill="#34495E"/>
<rect y="532" width="640" height="8" fill="#1B2733"/>
<path class="st h05" d="M0 0H640V540H0Z M218 246h204v218H218Z" fill-rule="evenodd" fill="#ECD9CB" fill-opacity=".1"/>
<path class="st h16" d="M0 0H640V540H0Z M218 246h204v218H218Z" fill-rule="evenodd" fill="url(#warm)"/>
<path class="st h21" d="M0 0H640V540H0Z M218 246h204v218H218Z" fill-rule="evenodd" fill="#0F1820" fill-opacity=".38"/>
<rect class="st h21" width="640" height="540" fill="url(#rain)"/>
<ellipse class="st h21" cx="320" cy="500" rx="120" ry="16" fill="#D59A4A" fill-opacity=".2"/>
</svg>"""

# shade positions per hour: transform, fabric colour, fabric opacity, bottom rail offset, top rail opacity, mesh, zebra
STATES = {
    'ca': {'h05': ('none', '#BDC3C7', '1', '200px', '0', 0, 0), 'h12': ('scaleY(.52)', '#34495E', '.86', '101.1px', '0', 1, 0),
           'h16': ('translateY(82.4px) scaleY(.6)', '#ECD9CB', '1', '200px', '1', 0, 0), 'h21': ('none', '#E9CBA7', '.92', '200px', '0', 0, 0)},
    'in': {'h05': ('none', '#BDC3C7', '1', '200px', '0', 0, 0), 'h12': ('scaleY(.6)', '#34495E', '.86', '117.6px', '0', 1, 0),
           'h16': ('scaleY(.82)', '#ECD9CB', '.0', '162.9px', '0', 0, 1), 'h21': ('none', '#E9CBA7', '.92', '200px', '0', 0, 0)},
}

CAPTIONS = {
    'ca': [('h05', '05:30', 'Dawn', 'Blackout roller in side channels. The nursery stays dark until seven.'),
           ('h12', '12:00', 'Noon', 'Solar shade with 3 percent openness. No glare on the laptop, and the harbour stays in view.'),
           ('h16', '16:00', 'Four', 'Top-down, bottom-up shade. Privacy from the sidewalk below, the last of the daylight above.'),
           ('h21', '21:00', 'Night', 'Motorized shade on a schedule. It lowers at bedtime, and nobody has to remember.')],
    'in': [('h05', '05:30', 'Dawn', 'Blackout roller blind. The east bedroom stays dark, and cooler, through the early sun.'),
           ('h12', '12:00', 'Noon', 'Sunscreen blind with 5 percent openness. The glare goes, and the view stays.'),
           ('h16', '16:00', 'Four', 'Zebra blind on the west glass. Dial the afternoon sun down without closing the room up.'),
           ('h21', '21:00', 'Night', 'Battery motorised blind. It still closes when the power goes in a storm.')],
}


def hour_css():
    """State rules shared by both scenes, scoped by the figure's data-scene attribute. Default state is 16:00."""
    out = ['.fab,.fabm,.fabz,.brail,.trail{transition:transform 1.1s cubic-bezier(.3,.7,.2,1),fill .9s ease,fill-opacity .9s ease,opacity .6s ease}',
           '.fab,.fabm,.fabz{transform-origin:0 258px}', '.st{opacity:0;transition:opacity .9s ease}', '.st.h16{opacity:1}', '.hcap .c16{display:block}']
    for sc, states in STATES.items():
        f = f'.hour[data-scene={sc}]'
        t, fill, fo, br, tro, mesh, zeb = states['h16']
        out.append(f'{f} .fab{{fill:{fill};fill-opacity:{fo};transform:{t}}}{f} .fabm{{transform:{t};opacity:{mesh}}}{f} .fabz{{transform:{t};opacity:{zeb}}}'
                   f'{f} .brail{{transform:translateY({br})}}{f} .trail{{transform:translateY(82.4px);opacity:{tro}}}')
        for h, (t, fill, fo, br, tro, mesh, zeb) in states.items():
            if h == 'h16':
                continue
            s = f'{f}:has(#{h}:checked)'
            out.append(f'{s} .st{{opacity:0}}{s} .st.{h}{{opacity:1}}{s} .hcap p{{display:none}}{s} .hcap .c{h[1:]}{{display:block}}')
            out.append(f'{s} .fab{{fill:{fill};fill-opacity:{fo};transform:{t}}}{s} .fabm{{transform:{t};opacity:{mesh}}}{s} .fabz{{transform:{t};opacity:{zeb}}}'
                       f'{s} .brail{{transform:translateY({br})}}{s} .trail{{transform:translateY(0);opacity:{tro}}}')
    return '\n'.join(out)
