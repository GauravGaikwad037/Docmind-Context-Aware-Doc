import { theme } from '$lib/stores';

/**
 * Reusable theme application logic that adheres to Open WebUI's theme infrastructure.
 * Updates the Svelte store, localStorage, document element CSS classes, and meta theme-color.
 */
export const applyTheme = (newTheme: string) => {
	theme.set(newTheme);
	if (typeof localStorage !== 'undefined') {
		localStorage.setItem('theme', newTheme);
	}

	const themes = ['dark', 'light', 'oled-dark'];
	let themeToApply =
		newTheme === 'oled-dark' ? 'dark' : newTheme === 'her' ? 'light' : newTheme;

	if (newTheme === 'system' && typeof window !== 'undefined') {
		themeToApply = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
	}

	if (typeof document !== 'undefined') {
		if (themeToApply === 'dark' && !newTheme.includes('oled')) {
			document.documentElement.style.setProperty('--color-gray-800', '#333');
			document.documentElement.style.setProperty('--color-gray-850', '#262626');
			document.documentElement.style.setProperty('--color-gray-900', '#171717');
			document.documentElement.style.setProperty('--color-gray-950', '#0d0d0d');
		}

		themes
			.filter((e) => e !== themeToApply)
			.forEach((e) => {
				e.split(' ').forEach((cls) => document.documentElement.classList.remove(cls));
			});

		themeToApply.split(' ').forEach((cls) => document.documentElement.classList.add(cls));

		const metaThemeColor = document.querySelector('meta[name="theme-color"]');
		if (metaThemeColor) {
			metaThemeColor.setAttribute('content', themeToApply === 'light' ? '#ffffff' : '#171717');
		}

		if (typeof window !== 'undefined' && (window as any).applyTheme) {
			(window as any).applyTheme();
		}
	}
};
