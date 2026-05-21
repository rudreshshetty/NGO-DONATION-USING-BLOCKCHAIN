/**
 * Theme Customizer - Easy Font Color & Style Management
 * Allows dynamic switching between color themes for better visibility
 */

const ThemeCustomizer = {
    // Available color themes
    themes: {
        default: {
            name: 'Default (Dark Blue)',
            sidebarBg: '#031b4e',
            sidebarText: '#ffffff',
            sidebarTextMuted: '#b8c5d6',
            sidebarActiveBg: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            sidebarHoverBg: 'rgba(255, 255, 255, 0.1)',
            primaryColor: '#2563eb',
        },
        lightGreen: {
            name: 'Light Green',
            sidebarBg: '#0d4c2a',
            sidebarText: '#ffffff',
            sidebarTextMuted: '#a8e6c5',
            sidebarActiveBg: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
            sidebarHoverBg: 'rgba(255, 255, 255, 0.15)',
            primaryColor: '#059669',
        },
        vibrantPurple: {
            name: 'Vibrant Purple',
            sidebarBg: '#2d1b4e',
            sidebarText: '#f3f0ff',
            sidebarTextMuted: '#d4c5f0',
            sidebarActiveBg: 'linear-gradient(135deg, #a855f7 0%, #9333ea 100%)',
            sidebarHoverBg: 'rgba(255, 255, 255, 0.12)',
            primaryColor: '#9333ea',
        },
        oceanBlue: {
            name: 'Ocean Blue',
            sidebarBg: '#0c3d5f',
            sidebarText: '#e0f2ff',
            sidebarTextMuted: '#7dd3fc',
            sidebarActiveBg: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
            sidebarHoverBg: 'rgba(255, 255, 255, 0.1)',
            primaryColor: '#0284c7',
        },
        deepRed: {
            name: 'Deep Red',
            sidebarBg: '#3f0f1c',
            sidebarText: '#fff5f7',
            sidebarTextMuted: '#fba6bb',
            sidebarActiveBg: 'linear-gradient(135deg, #dc2626 0%, #b91c1c 100%)',
            sidebarHoverBg: 'rgba(255, 255, 255, 0.12)',
            primaryColor: '#dc2626',
        },
        modernGray: {
            name: 'Modern Gray',
            sidebarBg: '#1f2937',
            sidebarText: '#f3f4f6',
            sidebarTextMuted: '#d1d5db',
            sidebarActiveBg: 'linear-gradient(135deg, #6366f1 0%, #4f46e5 100%)',
            sidebarHoverBg: 'rgba(255, 255, 255, 0.08)',
            primaryColor: '#4f46e5',
        },
    },

    // Initialize theme customizer
    init() {
        this.loadSavedTheme();
        this.createThemeSelector();
        this.addKeyboardShortcuts();
    },

    // Load previously saved theme from localStorage
    loadSavedTheme() {
        const savedTheme = localStorage.getItem('selectedTheme') || 'default';
        this.applyTheme(savedTheme);
    },

    // Apply theme by updating CSS variables
    applyTheme(themeName) {
        if (!this.themes[themeName]) {
            console.warn(`Theme "${themeName}" not found. Using default.`);
            themeName = 'default';
        }

        const theme = this.themes[themeName];
        const root = document.documentElement;

        // Update CSS variables
        root.style.setProperty('--sidebar-bg', theme.sidebarBg);
        root.style.setProperty('--sidebar-text', theme.sidebarText);
        root.style.setProperty('--sidebar-text-muted', theme.sidebarTextMuted);
        root.style.setProperty('--sidebar-active-bg', theme.sidebarActiveBg);
        root.style.setProperty('--sidebar-hover-bg', theme.sidebarHoverBg);
        root.style.setProperty('--primary-color', theme.primaryColor);

        // Save to localStorage
        localStorage.setItem('selectedTheme', themeName);

        // Update active indicator in selector
        document.querySelectorAll('.theme-btn').forEach(btn => {
            btn.classList.remove('active');
            if (btn.dataset.theme === themeName) {
                btn.classList.add('active');
            }
        });
    },

    // Create theme selector UI
    createThemeSelector() {
        const existingSelector = document.querySelector('.theme-selector');
        if (existingSelector) return; // Already exists

        // Create container
        const container = document.createElement('div');
        container.className = 'theme-selector';
        
        const title = document.createElement('div');
        title.className = 'theme-selector-title';
        title.textContent = '🎨 Font Color Theme';
        
        const buttonsContainer = document.createElement('div');
        buttonsContainer.className = 'theme-buttons';

        // Create buttons for each theme
        Object.keys(this.themes).forEach(themeName => {
            const btn = document.createElement('button');
            btn.className = 'theme-btn';
            btn.dataset.theme = themeName;
            btn.title = this.themes[themeName].name;
            btn.textContent = this.themes[themeName].name;
            btn.onclick = () => this.applyTheme(themeName);
            
            if (localStorage.getItem('selectedTheme') === themeName) {
                btn.classList.add('active');
            }
            
            buttonsContainer.appendChild(btn);
        });

        container.appendChild(title);
        container.appendChild(buttonsContainer);

        // Insert into page (after navbar)
        const navbar = document.querySelector('.navbar');
        if (navbar && navbar.nextElementSibling) {
            navbar.nextElementSibling.parentNode.insertBefore(container, navbar.nextElementSibling);
        } else {
            document.body.insertBefore(container, document.body.firstChild);
        }
    },

    // Add keyboard shortcuts for theme switching
    addKeyboardShortcuts() {
        const themeNames = Object.keys(this.themes);
        
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + Shift + T to toggle theme selector
            if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'T') {
                e.preventDefault();
                const selector = document.querySelector('.theme-selector');
                if (selector) {
                    selector.classList.toggle('collapsed');
                }
            }

            // Ctrl/Cmd + Shift + Arrow keys to cycle through themes
            if ((e.ctrlKey || e.metaKey) && e.shiftKey) {
                const currentTheme = localStorage.getItem('selectedTheme') || 'default';
                const currentIndex = themeNames.indexOf(currentTheme);
                
                if (e.key === 'ArrowRight') {
                    e.preventDefault();
                    const nextIndex = (currentIndex + 1) % themeNames.length;
                    this.applyTheme(themeNames[nextIndex]);
                } else if (e.key === 'ArrowLeft') {
                    e.preventDefault();
                    const prevIndex = (currentIndex - 1 + themeNames.length) % themeNames.length;
                    this.applyTheme(themeNames[prevIndex]);
                }
            }
        });
    },

    // Get current theme
    getCurrentTheme() {
        return localStorage.getItem('selectedTheme') || 'default';
    },

    // Add custom theme
    addCustomTheme(themeName, themeColors) {
        this.themes[themeName] = themeColors;
    }
};

// Initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => ThemeCustomizer.init());
} else {
    ThemeCustomizer.init();
}
