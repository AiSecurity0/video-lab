// Inside a pressure relief valve: a spring holds a disc tight on its seat.
// Rising air pressure lifts the disc, squeezing the spring, and air escapes out the side port.
// When the pressure drops, the spring pushes the disc back onto its seat.
// The cutaway and timing are illustrative; the parts are a simplified valve, not a product.
import * as T from 'three'
import { studio } from '../components/lighting/studio.js'
import { group, material, cyl, box, profile, mesh } from '../components/geometry/parts.js'
import { spring } from '../components/geometry/mechanism.js'
import { layer, grain, radial, mono, type, line, dot } from '../components/typography/draw.js'
import { leader } from '../components/typography/annotations.js'
import { rise } from '../components/transitions/masks.js'
import { clamp, gate, ramp, mix, track, out, glide, smooth } from '../components/motion.js'

const RO = 1.22, RI = 0.95                    // housing outer / inner radius
const WALL_BOT = -0.98, WALL_TOP = 1.72, CAP_TOP = 2.04
const SEAT_Y = -0.50, SEAT_BOT = -0.98, BORE = 0.46
const DISC_R = 0.72, DISC_H = 0.14, BOSS_TOP = -0.24
const TRAVEL = 0.50, TURNS = 5, SPRING_R = 0.58, WIRE = 0.095, OUT_Y = 0.55
const CYAN = '#66f3ff', WARM = '#ffb34b'

export const timeline = {
  duration: 18.5,
  events: { cut: 2.7, pressure: 5.85, lift: 7.9, release: 11.5, seated: 14.0, settled: 15.3 },
  captionMode: 'on',
  captionLook: {},
  captions: [
    [0.15, 'Inside a relief valve.'],
    [1.62, ''],
    [3.1, 'A spring holds the disc'],
    [4.19, 'tight against its seat.', true],
    [5.56, ''],
    [5.9, 'When pressure builds'],
    [6.67, 'under the disc,'],
    [7.76, ''],
    [7.98, 'it lifts,', true],
    [8.3, 'squeezing the spring,', true],
    [9.03, 'and air escapes'],
    [9.89, 'out the side.', true],
    [11.12, ''],
    [11.55, 'When the pressure drops,'],
    [12.72, 'the spring pushes the disc'],
    [13.67, 'back onto its seat.', true],
    [14.95, ''],
    [15.65, "That's a pressure"],
    [16.5, 'relief valve.', true],
    [17.7, '']
  ]
}

const DEBUG = false

function hoop(parent, mat, radius, tube, at) {
  const m = mesh(parent, new T.TorusGeometry(radius, tube, 12, 96), mat, at)
  m.rotation.x = Math.PI / 2
  return m
}
function halfLathe(parent, mat, pts, front) {
  const g = new T.LatheGeometry(
    pts.map((q) => new T.Vector2(...q)),
    64,
    front ? -Math.PI / 2 : Math.PI / 2,
    Math.PI,
  )
  return mesh(parent, g, mat)
}

// World-space route of the escaping air: under the disc, through the gap, up and out the side port.
const flowWorld = (lift) => {
  const g = -0.50 + lift * 0.5 + 0.015
  return [
    [0, -0.64, 0], [0.16, -0.57 + lift * 0.12, 0], [0.44, g, 0], [0.72, g, 0], [0.865, g + 0.16, 0],
    [0.865, 0.22, 0], [0.90, OUT_Y, 0], [1.10, OUT_Y, 0], [1.60, OUT_Y, 0], [2.10, OUT_Y, 0], [2.46, OUT_Y, 0],
  ]
}
// Just the push: inlet pipe up to the underside of the disc.
const pushWorld = (lift) => [[0, -2.78, 0], [0, -1.80, 0], [0, -1.05, 0], [0, -0.62, 0], [0, -0.56 + lift, 0]]

function samplePath(pts, u) {
  const seg = []
  let total = 0
  for (let i = 1; i < pts.length; i++) {
    const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
    seg.push(d); total += d
  }
  let target = clamp(u) * total, i = 0
  while (i < seg.length - 1 && target > seg[i]) { target -= seg[i]; i++ }
  const f = seg[i] > 0 ? clamp(target / seg[i]) : 0
  const a = pts[i], b = pts[i + 1]
  return { x: mix(a[0], b[0], f), y: mix(a[1], b[1], f), dx: (b[0] - a[0]) / (seg[i] || 1), dy: (b[1] - a[1]) / (seg[i] || 1), seg, total, i, f }
}
function strokeFrom(c, pts, u1) {
  const { seg, total } = samplePath(pts, 1)
  let rem = clamp(u1) * total
  c.beginPath()
  c.moveTo(pts[0][0], pts[0][1])
  for (let i = 0; i < seg.length; i++) {
    if (rem >= seg[i]) { c.lineTo(pts[i + 1][0], pts[i + 1][1]); rem -= seg[i] }
    else { const f = seg[i] ? rem / seg[i] : 0; c.lineTo(mix(pts[i][0], pts[i + 1][0], f), mix(pts[i][1], pts[i + 1][1], f)); break }
  }
  c.stroke()
}
function arrowHead(c, x, y, dx, dy, size, color) {
  const px = -dy, py = dx
  c.beginPath()
  c.moveTo(x + dx * size * 0.62, y + dy * size * 0.62)
  c.lineTo(x - dx * size * 0.55 + px * size * 0.52, y - dy * size * 0.55 + py * size * 0.52)
  c.lineTo(x - dx * size * 0.55 - px * size * 0.52, y - dy * size * 0.55 - py * size * 0.52)
  c.closePath()
  c.fillStyle = color
  c.fill()
}

function chapter(c, t0, a, label, title, sub, color = CYAN) {
  if (a <= 0.001) return
  layer(c, a, () => {
    const p = ramp(t0, 0, 0.54, out)
    c.translate(0, 24 * (1 - p) - (sub ? 0 : 28))
    for (let k = 0; k < 3; k++) line(c, [[105 + k * 14, 202], [117 + k * 14, 174]], color, 7)
    mono(c, label, 172, 198, 26, color, 'left', 0.115)
    rise(c, p, 320, 112, () => type(c, title, 99, 320, 104, { weight: 660, tracking: -0.06, limit: 878 }))
    if (sub)
      rise(c, ramp(t0, 0.07, 0.54, out), 435, 115, () =>
        type(c, sub, 99, 435, 128, { weight: 660, tracking: -0.065, limit: 880 }),
      )
  })
}

export default function build(c) {
  const s = studio(c, { exposure: 0.97 })
  const root = group(s.scene)
  const fixed = group(root)
  const front = group(root)
  const slider = group(root)
  const e = timeline.events

  const dbl = (color, metalness, roughness) => material(color, metalness, roughness, { side: T.DoubleSide })
  const M = {
    shell: dbl('#3b4859', 0.48, 0.33),
    shellFlat: material('#3b4859', 0.48, 0.33),
    inside: dbl('#2b3646', 0.42, 0.36),
    edge: material('#5a6b80', 0.42, 0.30),
    dark: material('#1a2230', 0.46, 0.36),
    steel: material('#c2cfdd', 0.93, 0.22),
    seat: dbl('#b9c8d8', 0.78, 0.30),
    brass: material('#ffab42', 0.88, 0.25),
    cyan: material('#22e3ff', 0.30, 0.24),
    cyanDark: material('#0e93b4', 0.36, 0.30),
    frontWall: material('#3b4859', 0.48, 0.33, { side: T.DoubleSide, transparent: true }),
    frontInner: material('#2b3646', 0.42, 0.36, { side: T.DoubleSide, transparent: true }),
    frontCap: material('#3b4859', 0.48, 0.33, { side: T.DoubleSide, transparent: true }),
  }

  // ---- fixed body: inlet, base, seat, back shell, back cap, outlet ----
  cyl(fixed, M.dark, 0.50, 1.55, [0, -2.00, 0], 64)                     // inlet pipe: -2.775 .. -1.225
  cyl(fixed, M.shellFlat, 0.66, 0.14, [0, -2.62, 0], 64)                 // inlet flange
  cyl(fixed, M.shellFlat, 0.64, 0.12, [0, -1.34, 0], 64)
  profile(fixed, M.shell, [[BORE, -1.22], [RO, -1.22], [RO, WALL_BOT], [BORE, WALL_BOT], [BORE, -1.22]])
  profile(fixed, M.seat, [[BORE, SEAT_BOT], [RI, SEAT_BOT], [RI, SEAT_Y], [0.63, SEAT_Y], [BORE, SEAT_Y - 0.06], [BORE, SEAT_BOT]])
  mesh(fixed, new T.CylinderGeometry(RO, RO, WALL_TOP - WALL_BOT, 72, 1, true, Math.PI / 2, Math.PI), M.shell)
  mesh(fixed, new T.CylinderGeometry(RI, RI, WALL_TOP - WALL_BOT, 72, 1, true, Math.PI / 2, Math.PI), M.inside)
  box(fixed, M.edge, [RO - RI, WALL_TOP - WALL_BOT, 0.04], [(RO + RI) / 2, (WALL_TOP + WALL_BOT) / 2, 0], 0)
  box(fixed, M.edge, [RO - RI, WALL_TOP - WALL_BOT, 0.04], [-(RO + RI) / 2, (WALL_TOP + WALL_BOT) / 2, 0], 0)
  const capPts = [[0.20, WALL_TOP], [RO, WALL_TOP], [RO, CAP_TOP], [0.20, CAP_TOP], [0.20, WALL_TOP]]
  halfLathe(fixed, M.shell, capPts, false)
  box(fixed, M.edge, [RO - 0.20, CAP_TOP - WALL_TOP, 0.04], [(RO + 0.20) / 2, (CAP_TOP + WALL_TOP) / 2, 0], 0)
  box(fixed, M.edge, [RO - 0.20, CAP_TOP - WALL_TOP, 0.04], [-(RO + 0.20) / 2, (CAP_TOP + WALL_TOP) / 2, 0], 0)
  const outlet = cyl(fixed, M.dark, 0.34, 1.60, [1.66, OUT_Y, 0], 64)
  outlet.rotation.z = Math.PI / 2
  const flange = cyl(fixed, M.shellFlat, 0.48, 0.12, [2.42, OUT_Y, 0], 64)
  flange.rotation.z = Math.PI / 2

  // ---- removable front half of the housing and cap (fades away at the cut) ----
  mesh(front, new T.CylinderGeometry(RO, RO, WALL_TOP - WALL_BOT, 72, 1, true, -Math.PI / 2, Math.PI), M.frontWall)
  mesh(front, new T.CylinderGeometry(RI, RI, WALL_TOP - WALL_BOT, 72, 1, true, -Math.PI / 2, Math.PI), M.frontInner)
  halfLathe(front, M.frontCap, capPts, true)

  // ---- moving disc, stem and knob ----
  cyl(slider, M.cyan, DISC_R, DISC_H, [0, SEAT_Y + DISC_H / 2, 0], 72)
  hoop(slider, M.cyanDark, DISC_R - 0.02, 0.04, [0, SEAT_Y + 0.03, 0])
  hoop(slider, M.cyanDark, DISC_R - 0.02, 0.034, [0, SEAT_Y + DISC_H - 0.012, 0])
  cyl(slider, M.cyan, 0.30, 0.12, [0, -0.30, 0], 48)
  cyl(slider, M.steel, 0.16, 2.56, [0, 0.92, 0], 48)
  cyl(slider, M.cyan, 0.36, 0.34, [0, 2.33, 0], 56)
  hoop(slider, M.cyanDark, 0.36, 0.03, [0, 2.25, 0])
  hoop(slider, M.cyanDark, 0.36, 0.03, [0, 2.41, 0])
  cyl(slider, M.cyanDark, 0.20, 0.08, [0, 2.54, 0], 40)

  const coil = spring(root, M.brass, { at: [0, BOSS_TOP, 0], radius: SPRING_R, wire: WIRE, turns: TURNS })
  const noise = grain(c, 0.048)
  const FRONT_MATS = [M.frontWall, M.frontInner, M.frontCap]

  return {
    duration: timeline.duration,
    draw(seconds) {
      const t = seconds
      const cut = ramp(t, e.cut, e.cut + 0.95, glide)
      const lift01 = Math.min(ramp(t, e.lift, e.lift + 0.8, out), 1 - ramp(t, e.release + 0.55, e.seated, glide))
      const lift = TRAVEL * lift01
      slider.position.y = lift
      coil.object.position.y = BOSS_TOP + lift
      coil.length(WALL_TOP - BOSS_TOP - lift)

      front.position.set(0.42 * cut, 0, 0.95 * cut)
      const op = 1 - clamp(cut * 1.04)
      for (const m of FRONT_MATS) { m.opacity = op; m.depthWrite = op > 0.55 }
      front.visible = op > 0.004
      front.traverse((o) => { if (o.isMesh) o.castShadow = op > 0.5 })

      c.fillStyle = '#090d13'
      c.fillRect(0, 0, 1080, 1920)
      radial(c, 300 + (400 * t) / timeline.duration, 820, 1060, 1190, ['#374451', '#1e2630', '#0a0e14'])
      radial(c, 120, 470, 950, 1020, ['#375b703e', '#173a4d1f', '#15253000'])
      s.scene.environmentRotation.y = -0.54 + t * 0.11
      s.main.position.x = -5 + 2 * Math.sin(t * 0.56)

      const pose = {
        height: track(t, [
          [0, 11.4], [e.cut, 10.2], [e.cut + 0.95, 8.9], [e.pressure, 8.4], [e.pressure + 1.3, 8.1],
          [e.lift, 8.1], [e.lift + 0.5, 8.0], [e.lift + 1.5, 7.8], [e.lift + 2.4, 6.0], [e.lift + 2.9, 5.8],
          [e.release, 5.8], [e.release + 0.55, 7.4], [e.release + 0.95, 7.4], [e.release + 1.9, 7.0], [e.seated, 6.2],
          [e.settled, 6.6], [e.settled + 1.3, 10.6], [timeline.duration, 11.2],
        ]),
        y: track(t, [
          [0, 0.30], [e.cut, 0.30], [e.cut + 0.95, 0.18], [e.pressure, 0.45], [e.pressure + 1.3, 0.42],
          [e.lift, 0.45], [e.lift + 0.5, 0.80], [e.lift + 1.5, 0.85], [e.lift + 2.4, 0.45], [e.lift + 2.9, 0.45],
          [e.release, 0.45], [e.release + 0.55, 1.25], [e.release + 0.95, 1.25], [e.release + 1.9, 1.00], [e.seated, 0.30],
          [e.settled, 0.30], [e.settled + 1.3, 0.30], [timeline.duration, 0.30],
        ]),
        x: track(t, [
          [0, 0.42], [e.cut, 0.42], [e.pressure, 0.50], [e.lift, 0.60], [e.lift + 1.5, 0.60], [e.lift + 2.4, 0.92],
          [e.release, 0.92], [e.release + 0.55, 0.62], [e.release + 1.9, 0.55], [e.seated, 0.45],
          [e.settled, 0.45], [e.settled + 1.3, 0.42], [timeline.duration, 0.42],
        ]),
        yaw: track(t, [
          [0, -26], [e.cut, -8], [e.cut + 0.95, 8], [e.pressure, 12], [e.pressure + 1.3, 14],
          [e.lift, 17], [e.lift + 0.5, 20], [e.lift + 1.5, 20], [e.lift + 2.4, 16], [e.release, 15],
          [e.release + 0.55, 12.5], [e.release + 1.9, 11], [e.seated, 10], [e.settled, 9],
          [e.settled + 1.3, -14], [timeline.duration, -20],
        ]),
        pitch: track(t, [
          [0, 15], [e.cut, 13], [e.cut + 0.95, 11], [e.pressure, 10.5], [e.pressure + 1.3, 10],
          [e.lift, 9.5], [e.lift + 1.5, 9], [e.lift + 2.4, 8.5], [e.release, 8.5],
          [e.release + 0.55, 9.5], [e.seated, 9.5], [e.settled, 9.5], [e.settled + 1.3, 13], [timeline.duration, 13.5],
        ]),
        fov: 26,
      }
      s.draw(pose, { blur: 1.8, focus: -0.6 })
      const P = (p) => s.project(s.scene, p)

      // ---- air graphics ----
      const press = ramp(t, e.pressure, e.pressure + 0.9, out)
      const pressA = gate(t, e.pressure, e.pressure + 0.45, e.release, e.release + 0.5)
      if (pressA > 0.002) {
        const pts = pushWorld(lift).map(P)
        layer(c, pressA, () => {
          c.save()
          c.shadowColor = CYAN; c.shadowBlur = 18
          c.lineCap = 'round'; c.lineJoin = 'round'
          c.lineWidth = 7; c.strokeStyle = CYAN
          strokeFrom(c, pts, press)
          c.restore()
          const tip = samplePath(pts, press)
          arrowHead(c, tip.x, tip.y, tip.dx, tip.dy, 34, CYAN)
          for (let i = 0; i < 5; i++) {
            const u = (((i / 5 + (t - e.pressure) * 0.42) % 1) + 1) % 1
            if (u > press * 0.96) continue
            const p = samplePath(pts, u)
            dot(c, p.x, p.y, 5.5, '#effdff')
          }
        })
      }
      const flowA = smooth(clamp(lift / (0.34 * TRAVEL)))
      if (flowA > 0.002) {
        const pts = flowWorld(lift).map(P)
        const reveal = ramp(t, e.lift + 0.15, e.lift + 1.15, out)
        layer(c, flowA, () => {
          c.save()
          c.shadowColor = WARM; c.shadowBlur = 20
          c.lineCap = 'round'; c.lineJoin = 'round'
          c.lineWidth = 7.5; c.strokeStyle = WARM
          strokeFrom(c, pts, reveal)
          c.restore()
          const tip = samplePath(pts, reveal)
          if (reveal > 0.985) arrowHead(c, tip.x, tip.y, tip.dx, tip.dy, 40, WARM)
          for (let i = 0; i < 10; i++) {
            const u = (((i / 10 + (t - e.lift) * 0.42) % 1) + 1) % 1
            if (u > reveal) continue
            const p = samplePath(pts, u)
            dot(c, p.x, p.y, 8, '#fff3dc')
          }
        })
      }

      noise()

      // ---- title and phase labels ----
      chapter(c, t, 1 - ramp(t, e.cut - 0.6, e.cut - 0.1), 'PRESSURE RELIEF VALVE', 'Inside a', 'relief valve.')
      chapter(c, t - e.pressure, gate(t, e.pressure, e.pressure + 0.3, e.pressure + 1.45, e.pressure + 1.75), '01   PRESSURE', 'Air pushes up')
      chapter(c, t - e.lift, gate(t, e.lift, e.lift + 0.3, e.lift + 1.35, e.lift + 1.65), '02   OPEN', 'Spring compresses', null, WARM)
      chapter(c, t - (e.release + 0.9), gate(t, e.release + 0.9, e.release + 1.2, e.release + 1.9, e.release + 2.1), '03   RELEASE', 'Spring reseats the disc')
      chapter(c, t - (e.settled + 0.6), gate(t, e.settled + 0.6, e.settled + 1.0, timeline.duration + 1, timeline.duration + 2), 'PRESSURE RELIEF VALVE', 'Sealed again.')

      // ---- part labels ----
      const intro = [
        ['Knob', slider, [0.30, 2.34, 0.26], 985, 560, 'right'],
        ['Outlet', 'world', [2.34, 0.86, 0.20], 985, 770, 'right'],
        ['Body', 'world', [-0.95, 1.10, 0.55], 95, 640, 'left'],
        ['Inlet', 'world', [-0.42, -2.25, 0.30], 95, 1290, 'left'],
      ]
      intro.forEach(([text, node, p, x, y, align], i) => {
        const a = gate(t, 0.95 + i * 0.13, 1.3 + i * 0.13, e.cut - 0.45, e.cut - 0.12)
        if (a > 0.002) leader(c, node === 'world' ? P(p) : s.project(node, p), [x, y], text, a, CYAN, { align, size: 40 })
      })
      const apart = [
        ['Stem', slider, [0.05, 1.05, 0.20], 985, 600, 'right'],
        ['Spring', 'world', [0.50, 0.80, 0.35], 95, 700, 'left'],
        ['Disc', slider, [0.62, -0.43, 0.30], 95, 1010, 'left'],
        ['Seat', 'world', [0.80, -0.58, 0.50], 985, 1000, 'right'],
      ]
      apart.forEach(([text, node, p, x, y, align], i) => {
        const a = gate(t, e.cut + 0.85 + i * 0.16, e.cut + 1.2 + i * 0.16, e.pressure - 0.5, e.pressure - 0.15)
        if (a > 0.002) leader(c, node === 'world' ? P(p) : s.project(node, p), [x, y], text, a, CYAN, { align, size: 40 })
      })

      if (DEBUG) {
        const dbg = (name, node, p, cw) => {
          const [x, y] = node === 'world' ? P(p) : s.project(node, p)
          dot(c, x, y, 5, '#ff59d6')
          mono(c, name + ' ' + Math.round(x) + ',' + Math.round(y), 540, cw, 24, '#ff59d6', 'center', 0.02)
        }
        const list = [
          ['knob', slider, [0.30, 2.34, 0.26]], ['outlet', 'world', [2.34, 0.86, 0.20]],
          ['body', 'world', [-0.95, 1.10, 0.55]], ['inlet', 'world', [-0.42, -2.25, 0.30]],
          ['stem', slider, [0.05, 1.05, 0.20]], ['spring', 'world', [0.50, 0.80, 0.35]],
          ['disc', slider, [0.62, -0.43, 0.30]], ['seat', 'world', [0.80, -0.58, 0.50]],
        ]
        list.slice(0, 4).forEach(([n, node, p], i) => dbg(n, node, p, 1610 + i * 30))
        list.slice(4).forEach(([n, node, p], i) => dbg(n, node, p, 1750 + i * 30))
      }
    },
  }
}
