"""The language switch shows small flags, Italian first (asked for on 2026-12-28)."""
ORDER=('it','en','de')
_svg=lambda body:f'<svg class="flag" viewBox="0 0 60 40" aria-hidden="true">{body}</svg>'
FLAG={
 'it':_svg('<path fill="#009246" d="M0 0h20v40H0z"/><path fill="#fff" d="M20 0h20v40H20z"/><path fill="#ce2b37" d="M40 0h20v40H40z"/>'),
 'en':_svg('<path fill="#012169" d="M0 0h60v40H0z"/><path d="M0 0l60 40M60 0 0 40" stroke="#fff" stroke-width="8"/><path d="M0 0l60 40M60 0 0 40" stroke="#c8102e" stroke-width="2.6"/><path d="M30 0v40M0 20h60" stroke="#fff" stroke-width="13"/><path d="M30 0v40M0 20h60" stroke="#c8102e" stroke-width="8"/>'),
 'de':_svg('<path d="M0 0h60v13.4H0z"/><path fill="#dd0000" d="M0 13.3h60v13.4H0z"/><path fill="#ffce00" d="M0 26.6h60v13.4H0z"/>'),
}

# the tab icon, in the light style: an ink needle with a rose thread on white (the user chose it on 2026-12-28)
_fav=("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
      "<rect x='.75' y='.75' width='30.5' height='30.5' rx='8' fill='#fff' stroke='#e4dedc' stroke-width='1.5'/>"
      "<path d='M8.5 23.5 22 10' stroke='#2a1518' stroke-width='2.6' stroke-linecap='round'/>"
      "<path d='M7 25l2-2.2' stroke='#2a1518' stroke-width='1.6' stroke-linecap='round'/>"
      "<ellipse cx='22.8' cy='9.2' rx='1.3' ry='2.4' transform='rotate(45 22.8 9.2)' fill='none' stroke='#2a1518' stroke-width='1.4'/>"
      "<path d='M23.3 8.7c4 1.5 3 6-1 7.5s-7 3.8-4.5 7.3 6.5 1.5 6.5-1' fill='none' stroke='#d48a95' stroke-width='1.9' stroke-linecap='round'/></svg>")
FAV='data:image/svg+xml,'+_fav.replace('<','%3C').replace('>','%3E').replace('#','%23')
