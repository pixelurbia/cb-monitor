/*
    CB Scan Open: KWin window open/close animation for the CB Monitor theme.

    Open  (~220 ms): a 2 px line draws out from the centre to full width,
                     then the window opens to full height around that line.
    Close (~150 ms): the window collapses to a line, then the line fades.

    Durations go through animationTime(), so they follow
    System Settings > Animation speed, and are skipped when it is set to Instant.
*/
"use strict";

const LINE_PX = 2;

class ScanOpenEffect {
    constructor() {
        effect.configChanged.connect(this.loadConfig.bind(this));
        effects.windowAdded.connect(this.onAdded.bind(this));
        effects.windowClosed.connect(this.onClosed.bind(this));
        effects.windowDataChanged.connect(this.onDataChanged.bind(this));
        this.loadConfig();
    }

    loadConfig() {
        this.drawTime = animationTime(110);   // line draws across
        this.openTime = animationTime(110);   // window opens to full height
        this.closeTime = animationTime(150);
    }

    lineRatio(window) {
        const h = window.expandedGeometry.height;
        return h > 0 ? Math.min(1, LINE_PX / h) : 0.01;
    }

    shouldAnimate(window, grabRole) {
        if (effects.hasActiveFullScreenEffect) return false;
        if (effect.isGrabbed(window, grabRole)) return false;
        return window.canBeAnimatedByToplevelOpenCloseEffect && window.visible;
    }

    onAdded(window) {
        if (!this.shouldAnimate(window, Effect.WindowAddedGrabRole)) return;
        if (this.drawTime + this.openTime <= 0) return;
        const line = this.lineRatio(window);
        window.cbOpen = animate({
            window: window,
            animations: [
                {   // 1. line draws out from the centre
                    type: Effect.Clip,
                    duration: this.drawTime,
                    curve: QEasingCurve.OutCubic,
                    from: { value1: 0.0, value2: line },
                    to: { value1: 1.0, value2: line }
                },
                {   // 2. window opens to full height around the line
                    type: Effect.Clip,
                    delay: this.drawTime,
                    duration: this.openTime,
                    curve: QEasingCurve.OutCubic,
                    from: { value1: 1.0, value2: line },
                    to: { value1: 1.0, value2: 1.0 }
                }
            ]
        });
    }

    onClosed(window) {
        if (!this.shouldAnimate(window, Effect.WindowClosedGrabRole)) return;
        if (window.skipsCloseAnimation || this.closeTime <= 0) return;
        if (window.cbOpen) {
            cancel(window.cbOpen);
            delete window.cbOpen;
        }
        const line = this.lineRatio(window);
        window.cbClose = animate({
            window: window,
            animations: [
                {   // collapse to a line
                    type: Effect.Clip,
                    duration: Math.round(this.closeTime * 0.7),
                    curve: QEasingCurve.InCubic,
                    from: { value1: 1.0, value2: 1.0 },
                    to: { value1: 1.0, value2: line }
                },
                {   // the line fades out
                    type: Effect.Opacity,
                    delay: Math.round(this.closeTime * 0.55),
                    duration: Math.round(this.closeTime * 0.45),
                    curve: QEasingCurve.Linear,
                    to: 0.0
                }
            ]
        });
    }

    onDataChanged(window, role) {
        if (role === Effect.WindowAddedGrabRole && window.cbOpen && effect.isGrabbed(window, role)) {
            cancel(window.cbOpen);
            delete window.cbOpen;
        } else if (role === Effect.WindowClosedGrabRole && window.cbClose && effect.isGrabbed(window, role)) {
            cancel(window.cbClose);
            delete window.cbClose;
        }
    }
}

new ScanOpenEffect();
