"""The language switch shows small flags, Italian first (asked for on 2026-12-28)."""
ORDER=('it','en','de')
_svg=lambda body:f'<svg class="flag" viewBox="0 0 60 40" aria-hidden="true">{body}</svg>'
FLAG={
 'it':_svg('<path fill="#009246" d="M0 0h20v40H0z"/><path fill="#fff" d="M20 0h20v40H20z"/><path fill="#ce2b37" d="M40 0h20v40H40z"/>'),
 'en':_svg('<path fill="#012169" d="M0 0h60v40H0z"/><path d="M0 0l60 40M60 0 0 40" stroke="#fff" stroke-width="8"/><path d="M0 0l60 40M60 0 0 40" stroke="#c8102e" stroke-width="2.6"/><path d="M30 0v40M0 20h60" stroke="#fff" stroke-width="13"/><path d="M30 0v40M0 20h60" stroke="#c8102e" stroke-width="8"/>'),
 'de':_svg('<path d="M0 0h60v13.4H0z"/><path fill="#dd0000" d="M0 13.3h60v13.4H0z"/><path fill="#ffce00" d="M0 26.6h60v13.4H0z"/>'),
}

# the tab icon: the dark red spool for now; the user is choosing a lighter colour (2026-12-28)
FAV="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%237c1220'/%3E%3Cpath d='M11 6h10v3h-2v14h2v3H11v-3h2V9h-2z' fill='%23fff4ea'/%3E%3Cpath d='M13 12h6M13 16h6M13 20h6' stroke='%237c1220' stroke-width='1.4'/%3E%3C/svg%3E"
