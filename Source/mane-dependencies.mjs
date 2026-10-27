// Renders the hand-drawn dependency scheme of the Mane packages, plus one variant per package
// (mane-dependencies-<package>.mjs) that circles it in red with a "this package" note.
//
// The boxes and arrows mirror the packages' package.json dependencies and asmdef references.
// Keep them in sync when a package gains or drops a dependency. All variants share one canvas
// (the d.include call below); recompute it from the printed layout if boxes move.
//
// Requires the draw-block-scheme renderer (~/.claude/skills/draw-block-scheme), Node 18+ and
// a local Chrome, Chromium or Edge.
//
// Usage, from this folder (writes <name>.png at 2x and <name>.svg for each of the six images):
//     for f in mane-dependencies*.mjs; do
//         node ~/.claude/skills/draw-block-scheme/scripts/render.mjs "$f" --out "<out dir>/${f%.mjs}" --preview 0
//     done

// Where each package's note goes: under the family frame, or beside a top-row box.
const HIGHLIGHTS = {
    'ManeTools-dotNET': { node: 'D', note: 'below', ring: { padX: 55 } },
    'ManeTools-Unity': { node: 'U', note: 'below', ring: { padX: 55 } },
    'ManeTools-UnityUI': { node: 'UI', note: 'below', ring: { padX: 55 } },
    'ManeText': { node: 'MT', note: 'right', ring: {} },
    'DOTween-UI-controller': { node: 'DC', note: 'left', ring: { padX: 40 } },
    'Sound-Maneger': { node: 'SM', note: 'aboveLeft', ring: { padX: 40 } },
};

export function scheme(d, pkg) {
    const ours = (color) => ({ color, fill: 'solid' });
    const N = d.nodes({
        D: { title: 'ManeTools\ndotNET', ...ours('orange') },
        U: { title: 'ManeTools\nUnity', ...ours('orange') },
        UI: { title: 'ManeTools\nUnityUI', ...ours('orange') },
        MT: { title: 'ManeText', ...ours('pink') },
        DC: { title: 'DOTween UI Controller', ...ours('pink') },
        SM: { title: 'Sound Maneger', ...ours('pink') },
        G: { title: 'Unity UI', sub: '+ TextMeshPro', color: 'blue' },
        T: { title: 'DOTween', sub: 'free or Pro', color: 'green' },
        A: { title: 'Addressables', sub: 'optional', color: 'blue' },
        E: { title: 'Unity', sub: '6.0.81 or newer', color: 'blue', h: 92 },
        NET: { title: '.NET', color: 'violet', h: 92 },
    });

    // Rows, top to bottom: the other Mane packages, the family row, then the Unity and .NET slabs and the legend.
    const [y1, y2, y3, y4] = [0, 290, 554, 746];
    d.sameWidth(N.D, N.U, N.UI);
    d.sameHeight(N.D, N.U, N.UI, N.G, N.T, N.A, N.MT, N.DC, N.SM);
    d.row([N.D, N.U, N.UI], { x: 30, y: y2, gap: 84 });
    N.G.at(N.UI.right + 128, y2);
    N.T.at(N.G.right + 64, y2);
    N.A.at(N.T.right + 64, y2);

    // Sound Maneger sits over the gap between ManeTools-dotNET and ManeTools-Unity, the two it needs.
    // ManeText sits right of it, over ManeTools-Unity. DOTween UI Controller sits over its two external
    // targets; its arrow to ManeTools-Unity passes above ManeTools-UnityUI, so nothing crosses.
    N.SM.cx = N.D.right + 42;
    N.SM.y = y1;
    N.MT.at(N.SM.right + 60, y1);
    N.DC.cx = (N.G.cx + N.T.cx) / 2;
    N.DC.y = y1;

    // Slabs: Unity starts right of ManeTools-dotNET (which needs only .NET), .NET spans everything.
    N.E.span(N.D.right + 42, N.A.right);
    N.E.y = y3;
    N.NET.span(N.D.x - 30, N.A.right);
    N.NET.y = y4;

    d.legend({
        x: N.NET.x,
        y: N.NET.bottom + 60,
        items: [
            { color: 'orange', fill: 'solid', label: 'ManeTools Family' },
            { color: 'pink', fill: 'solid', label: 'Other Mane packages' },
            { color: 'blue', label: 'Unity & Unity packages' },
            { color: 'green', label: 'Third-party asset' },
            { color: 'violet', label: '.NET' },
            { arrow: true, label: 'depends on' },
            { arrow: true, dashed: true, label: 'optional, switches on when installed' },
        ],
    });

    // Extra label room keeps the circle around ManeTools-dotNET clear of the family label.
    const family = d.group([N.D, N.U, N.UI], { label: 'ManeTools Family', color: 'orange', labelSpace: 70 });

    // Sound Maneger's weak link to Addressables (a version define in its asmdef) runs above the top row.
    const roof = y1 - 70;
    d.arrow(N.SM, N.A, {
        via: [[N.SM.cx, roof], [N.A.cx, roof]],
        dashed: true,
        label: 'optional',
        labelAt: 0.5,
    });
    // The way into ManeTools-Dotnet from above is blocked by the family label, so go around the frame's left edge.
    d.arrow(N.SM, N.D, { via: [[-50, N.SM.cy], [-50, N.D.cy]] });
    d.arrow(N.SM, N.U, { from: 'bottom:0.7', to: 'top:0.2' });

    // The three arrows into ManeTools-Unity come from above: keep their tips apart.
    d.arrow(N.MT, N.U, { from: 'bottom:0.3', to: 'top:0.5' });
    d.arrow(N.DC, N.U, { bend: 26, to: 'top:0.8', label: 'editor only', labelAt: 0.42 });
    d.arrow(N.DC, N.G);
    d.arrow(N.DC, N.T);
    d.arrow(N.UI, N.U);
    d.arrow(N.U, N.D);
    d.arrow(N.UI, N.G);
    d.arrow(N.D, N.NET);
    d.arrow(N.U, N.E);
    d.arrow(N.G, N.E);
    d.arrow(N.T, N.E);
    d.arrow(N.A, N.E);
    d.arrow(N.E, N.NET);

    if (!pkg) return;
    const h = HIGHLIGHTS[pkg];
    if (!h) throw new Error(`unknown package "${pkg}": use ${Object.keys(HIGHLIGHTS).join(', ')}`);
    // One canvas for all six variants: the union of their circles, taken from the render layout
    // (the Sound Maneger note sets the left edge, the "optional" arrow the top, the legend the bottom).
    d.include(-125, -75, 1965, 1220);
    const target = N[h.node];
    const ring = d.circle(target, h.ring);
    const size = 30, top = target.cy - (size * 1.25) / 2;
    if (h.note === 'below') {
        // Right of the box's own arrow down to the slabs, pointing back up at the circle.
        const note = d.text('this package', { x: target.cx + 40, y: family.frame().bottom + 50, size, color: 'red' });
        d.arrow(note, ring, { color: 'red', width: 3, from: 'top:0.3', to: 'bottom:0.7' });
    } else if (h.note === 'right') {
        const note = d.text('this package', { x: ring.frame().right + 70, y: top, size, color: 'red' });
        d.arrow(note, ring, { color: 'red', width: 3 });
    } else if (h.note === 'aboveLeft') {
        // The left of the box is taken by the arrow around the family frame, so the note goes above it.
        const note = d.text('this package', { x: ring.frame().x - 50, y: ring.frame().y - 30, size, color: 'red', anchor: 'end' });
        d.arrow(note, ring, { color: 'red', width: 3 });
    } else {
        const note = d.text('this package', { x: ring.frame().x - 70, y: top, size, color: 'red', anchor: 'end' });
        d.arrow(note, ring, { color: 'red', width: 3 });
    }
}

export default (d) => scheme(d);
