// Why does a rubber ball bounce? At contact the rubber squashes flat, stores the squeeze
// like a spring, then springs back and pushes off the floor. Slow-motion close-up, then replay.
// The contact is stretched in time so the deformation is visible; heights are illustrative.
import * as T from 'three'
import { studio } from '../components/lighting/studio.js'
import { court } from '../components/geometry/sport.js'
import { mesh, material } from '../components/geometry/parts.js'
import { tag } from '../components/typography/shorts.js'
import { layer, grain } from '../components/typography/draw.js'
import { seed, clamp, gate, ramp, mix, track } from '../components/motion.js'

export const timeline = {
  duration: 21.5,
  events: { drop: 1.9, impact: 3.05, why: 5.0, slow: 8.0, touch: 9.8, hold: 12.0, push: 15.0, replay: 18.5 },
  captionMode: 'on',
  captionLook: {},
  captions: [
    [0.15, 'Watch this rubber ball.'],
    [1.7, ''],
    [2.02, 'Drop it,'],
    [2.29, 'and it bounces back up.', true],
    [3.85, ''],
    [5.04, "But why doesn't"],
    [5.9, 'it just stop?'],
    [6.7, ''],
    [9.0, 'At the bottom,'],
    [9.87, 'the ball squashes flat.', true],
    [11.0, ''],
    [12.32, 'That squeeze is stored'],
    [13.44, 'like a spring.', true],
    [14.55, ''],
    [15.05, 'Then it springs back'],
    [16.0, 'and pushes off the floor.', true],
    [17.6, ''],
    [18.82, 'Watch it again.'],
    [19.53, 'Squash.', true],
    [20.14, 'Spring.', true],
    [20.55, 'Bounce.', true]
  ]
}

const R = .82, H = 4.4, TU = 1.15, U_RATE = .86
// Height (world units above the floor, to ball centre) and duration of each hop after a contact.
const hops = [{ h: 2.6, d: 1.0 }, { h: 1.55, d: .8 }, { h: .85, d: .6 }, { h: .42, d: .46 }, { h: .18, d: .34 }]
// Contact duration and squash depth. The first contact is the one explained in the close-up.
const contacts = [[.16, .36], [.10, .24], [.08, .15], [.065, .09], [.055, .05], [.055, .05]]
const U_END = 1 + contacts.reduce((a, c) => a + c[0], 0) + hops.reduce((a, h) => a + h.d, 0)

// One action-time function drives the wide shot, the slow-motion close-up and the replay.
export function bounceState(u) {
  if (u <= 1) { const f = clamp(u); return { y: R + H * (1 - f * f), sy: 1 } }
  let rem = u - 1
  for (let k = 0; k < contacts.length; k++) {
    const [sd, depth] = contacts[k]
    if (rem < sd) { const sy = 1 - depth * Math.sin(Math.PI * rem / sd); return { y: R * sy, sy } }
    rem -= sd
    if (k === hops.length) return { y: R, sy: 1 }
    const hop = hops[k]
    if (rem < hop.d) { const s = rem / hop.d; return { y: R + 4 * hop.h * s * (1 - s), sy: 1 } }
    rem -= hop.d
  }
  return { y: R, sy: 1 }
}

// Smooth red rubber bouncy ball with two cream stripes, so the squash and spin read clearly.
function rubberBall(scene, radius) {
  const w = 1024, h = 512
  const bitmap = document.createElement('canvas')
  bitmap.width = w; bitmap.height = h
  const g = bitmap.getContext('2d')
  const grad = g.createLinearGradient(0, 0, 0, h)
  grad.addColorStop(0, '#ff5b2c'); grad.addColorStop(.48, '#ef3419'); grad.addColorStop(1, '#c91f10')
  g.fillStyle = grad; g.fillRect(0, 0, w, h)
  const rnd = seed(91)
  for (let i = 0; i < 5200; i++) {
    g.fillStyle = rnd() > .5 ? 'rgba(255,170,120,.10)' : 'rgba(70,8,0,.12)'
    g.beginPath(); g.arc(rnd() * w, rnd() * h, .6 + rnd() * 1.7, 0, 2 * Math.PI); g.fill()
  }
  g.lineCap = 'round'; g.strokeStyle = '#fff2d8'; g.lineWidth = 30
  for (const [y0, ph] of [[h * .30, .4], [h * .70, 2.7]]) {
    g.beginPath()
    for (let x = 0; x <= w; x += 6) {
      const y = y0 + 46 * Math.sin(x / w * Math.PI * 4 + ph)
      if (x === 0) g.moveTo(x, y); else g.lineTo(x, y)
    }
    g.stroke()
  }
  const texture = new T.CanvasTexture(bitmap)
  texture.colorSpace = T.SRGBColorSpace; texture.anisotropy = 8
  const mat = material('#ffffff', 0, .32, { map: texture, bumpMap: texture, bumpScale: .0035 })
  return mesh(scene, new T.SphereGeometry(radius, 112, 80), mat)
}

function vector(c, x, y, up, color) {
  c.save(); c.translate(x, y); if (up) c.rotate(Math.PI)
  c.shadowColor = '#00163466'; c.shadowBlur = 14; c.shadowOffsetY = 7
  const a = new Path2D('M-17 -81 H17 V10 H49 L0 83 L-49 10 H-17 Z')
  c.fillStyle = color; c.lineWidth = 6; c.strokeStyle = 'white'; c.stroke(a); c.fill(a); c.restore()
}

export default c => {
  const s = studio(c, { key: 2.08, rim: 2.42, fill: .78, tint: 0xcfe9ff, exposure: 1.12 })
  const rubber = rubberBall(s.scene, R)
  const shadow = court(s, '#096fa0')
  const noise = grain(c, .033)
  s.main.position.set(-4.3, 7.8, 4)
  const e = timeline.events
  return {
    duration: timeline.duration,
    draw(t) {
      const replay = t >= e.replay, close = t >= e.slow && !replay
      let u
      if (replay) u = Math.min(U_END, (t - e.replay) * U_RATE)
      else if (close) u = track(t, [[e.slow, .84], [e.touch, 1.0], [e.hold, 1.08], [e.push, 1.08], [e.push + .7, 1.17], [e.replay, 1.55]])
      else u = Math.max(0, (t - e.drop) / TU)
      const st = bounceState(u)
      // While the ball is held squashed, let it tremble a little like a loaded spring.
      const quiver = close && t > e.hold + .1 && t < e.push - .05 ? .014 * Math.sin((t - e.hold) * 9) : 0
      const sy = st.sy + quiver
      rubber.position.y = st.y
      rubber.scale.set(1 / Math.sqrt(sy), sy, 1 / Math.sqrt(sy))
      rubber.rotation.set(.34 + u * .12, .62 + Math.min(t, e.drop) * .55 + u * .42, .2 - u * .1)
      shadow(st.y)
      let shot
      if (replay) {
        const rp = clamp((t - e.replay) / (timeline.duration - e.replay))
        shot = {
          height: track(t, [[e.replay, 9.4], [timeline.duration, 8.6]]),
          y: track(t, [[e.replay, 2.55], [e.replay + 1.1, 1.85], [e.replay + 2.6, 2.15], [timeline.duration, 1.95]]),
          yaw: mix(11, 6.5, rp),
          pitch: mix(7.2, 5.2, rp),
          fov: 32
        }
      } else if (close) {
        shot = {
          height: track(t, [[e.slow, 6.0], [e.touch - .35, 5.1], [e.touch, 4.8], [e.hold, 4.65], [e.push, 4.65], [e.push + .8, 4.75], [e.replay, 5.6]]),
          y: .45 + .40 * st.y,
          yaw: mix(-10, 16, ramp(t, e.slow, e.replay)),
          pitch: mix(5, -3, ramp(t, e.slow, e.replay)),
          fov: 32
        }
      } else {
        shot = {
          height: track(t, [[0, 9.9], [e.drop, 9.4], [e.drop + .65, 8.2], [e.drop + TU, 7.4], [e.slow, 7.05]]),
          y: track(t, [[0, 2.38], [e.drop, 2.3], [e.drop + .65, 2.0], [e.drop + TU, 1.70], [e.slow, 1.65]]),
          yaw: track(t, [[0, -17], [e.drop + TU, -4], [e.slow, 6]]),
          pitch: track(t, [[0, 6.5], [e.drop + TU, 5.5], [e.slow, 4.5]]),
          fov: 32
        }
      }
      s.draw(shot, { blur: 2.2, focus: -.22 })
      // Direction arrows only in the close-up: yellow down before contact, orange up after release.
      layer(c, gate(t, e.slow + .35, e.slow + .65, e.touch - .28, e.touch - .04), () => vector(c, 110, 585 - 26 * Math.sin(t * 6), false, '#ffd21f'))
      layer(c, gate(t, e.push - .08, e.push + .16, e.replay - .5, e.replay - .2), () => vector(c, 970, 560 + 26 * Math.sin(t * 6), true, '#ff5420'))
      if (replay) layer(c, gate(t, e.replay, e.replay + .13, e.replay + .95, e.replay + 1.25), () => tag(c, 'REPLAY', 540, 230, '#ed392b', '#fff', 42))
      noise()
    }
  }
}
