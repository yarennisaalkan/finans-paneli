export function toggleTheme(): 'light' | 'dark' {
  const current = document.documentElement.getAttribute('data-theme')
  const next = current === 'dark' ? 'light' : 'dark'
  document.documentElement.setAttribute('data-theme', next)
  localStorage.setItem('theme', next)
  return next
}

export function initTheme(): void {
  const saved = (localStorage.getItem('theme') as 'light' | 'dark') || 'light'
  document.documentElement.setAttribute('data-theme', saved)
}
