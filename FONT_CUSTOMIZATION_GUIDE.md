# Font Clarity & Color Customization Guide

## Overview
Your Donor Portal has been enhanced with:
- **Improved Font Clarity** - Better readability with enhanced typography
- **Easy Color Theme Switching** - 6 professional color themes for better visibility
- **Customizable Font Colors** - Dynamic CSS variables for easy style changes

---

## 🎨 Color Themes Available

The theme customizer provides 6 beautiful, professionally-designed color themes:

### 1. **Default (Dark Blue)** 
   - Professional dark blue sidebar with white text
   - Classic, business-like appearance
   - Purple gradient active buttons

### 2. **Light Green**
   - Calming green sidebar theme
   - Excellent for environmental/NGO organizations
   - Green gradient accent buttons

### 3. **Vibrant Purple**
   - Modern, creative purple theme
   - Eye-catching and energetic
   - Purple gradient highlights

### 4. **Ocean Blue**
   - Fresh, clean blue theme
   - Great for trust and stability
   - Cyan accent colors

### 5. **Deep Red**
   - Bold, impactful red theme
   - Perfect for urgent/donation-focused messaging
   - Red gradient accents

### 6. **Modern Gray**
   - Minimalist, contemporary gray theme
   - Professional and neutral
   - Indigo accent colors

---

## 📖 How to Use Theme Customizer

### Visual Theme Selector
A theme selector bar appears at the top of your application showing all available themes.

**Steps:**
1. Look for the "🎨 Font Color Theme" bar at the top
2. Click any theme button to instantly apply it
3. Your choice is automatically saved and will persist on future visits

### Keyboard Shortcuts
For power users, use these keyboard shortcuts:

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+T` (or `Cmd+Shift+T` on Mac) | Toggle theme selector visibility |
| `Ctrl+Shift+→` | Switch to next theme |
| `Ctrl+Shift+←` | Switch to previous theme |

---

## ✨ Font Clarity Improvements

### Typography Enhancements:
- **Font Rendering**: Enhanced anti-aliasing for crisp, clear text
- **Font Weight**: Improved weight hierarchy for better visual distinction
- **Letter Spacing**: Added letter spacing for improved readability
- **Line Height**: Optimized line heights for comfortable reading
- **Font Size**: Consistent, accessible sizing throughout the app

### CSS Custom Properties:
All typography is now controlled by CSS variables, making it easy to adjust:

```css
--font-weight-regular: 400
--font-weight-medium: 500
--font-weight-semibold: 600
--font-weight-bold: 700

--line-height-tight: 1.4
--line-height-normal: 1.6
--line-height-relaxed: 1.8

--letter-spacing-tight: -0.5px
--letter-spacing-normal: 0px
--letter-spacing-wide: 0.5px
```

---

## 🎯 Sidebar Navigation Improvements

### Enhanced Sidebar Links:
- **Clear Text Hierarchy**: Active links are bold and highlighted
- **Hover Effects**: Smooth transitions with visual feedback
- **Better Contrast**: Improved text contrast for accessibility
- **Icon Support**: Emojis and icons display clearly alongside text
- **Smooth Animations**: 300ms transitions for a polished feel

### Active Link Styling:
- Bold font weight (700)
- Gradient background (gradient varies by theme)
- Glow effect for visual emphasis
- Slight animation on hover

---

## 🔧 Customization for Developers

### Adding Custom Themes

Edit `static/theme-customizer.js` and add your theme:

```javascript
customTheme: {
    name: 'Your Theme Name',
    sidebarBg: '#YOUR_COLOR',
    sidebarText: '#FFFFFF',
    sidebarTextMuted: '#YOURCOLOR',
    sidebarActiveBg: 'linear-gradient(135deg, #COLOR1 0%, #COLOR2 100%)',
    sidebarHoverBg: 'rgba(255, 255, 255, 0.1)',
    primaryColor: '#YOURCOLOR',
}
```

Then use: `ThemeCustomizer.applyTheme('customTheme')`

### Modifying CSS Variables

Edit `static/css/dashboard.css` `:root` selector to change colors globally:

```css
:root {
    --sidebar-bg: #YOUR_COLOR;
    --sidebar-text: #FFFFFF;
    /* ... other variables ... */
}
```

### Changing Font Properties

Edit the CSS variables in both `style.css` and `dashboard.css`:

```css
--font-size-base: 16px;
--font-weight-bold: 700;
--line-height-normal: 1.6;
--letter-spacing-wide: 0.5px;
```

---

## 📱 Responsive Design

The theme selector is fully responsive:
- **Desktop**: Full theme buttons with descriptions
- **Tablet**: Compact button layout
- **Mobile**: Minimal spacing, optimized for touch

---

## 🌐 Browser Support

- Chrome/Edge 88+
- Firefox 87+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Mobile)

---

## 💾 Data Storage

- Theme preference is saved in browser's **localStorage**
- No server-side storage required
- Preference persists across sessions
- Clear browser data to reset to default theme

---

## 🎓 Accessibility

- **WCAG AA compliant** color contrasts
- **Font sizing** follows accessibility guidelines
- **Keyboard navigation** fully supported
- **Focus indicators** clearly visible on all interactive elements

---

## 📝 Files Modified/Created

### Modified Files:
- `static/style.css` - Enhanced typography with CSS variables
- `static/css/dashboard.css` - Improved sidebar styling and color customization
- `templates/base.html` - Added theme customizer links

### New Files:
- `static/theme-customizer.js` - Theme switching logic and management
- `static/css/theme-selector.css` - Theme selector UI styling

---

## 🐛 Troubleshooting

### Theme not saving?
- Check if localStorage is enabled in your browser
- Clear browser cookies and try again

### Text too small/large?
- Adjust `--font-size-base` in CSS variables
- Increase `--line-height-normal` for more spacing

### Colors not changing?
- Clear browser cache (Ctrl+Shift+Delete)
- Ensure JavaScript is enabled
- Check browser console for errors (F12)

### Keyboard shortcuts not working?
- Some keyboard shortcuts may be reserved by your OS
- Try using the visual theme selector buttons instead

---

## 📞 Support

For more customization or issues:
1. Check browser console (F12 → Console tab)
2. Verify all CSS files are loading (F12 → Network tab)
3. Test in an incognito/private window to exclude extensions

---

**Updated**: May 2026  
**Version**: 1.0  
**Author**: Donor Portal Development Team
