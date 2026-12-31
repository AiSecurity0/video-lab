// India vs Bangladesh — only position and shape (no statistics).
// Relief map with a Natural Earth II detail patch for South Asia (assets/southasia.jpg).
import { reliefFilm } from '../styles/relief-map/scene.js'

export const timeline = {
  duration: 17,
  events: { zoom: 1.85, tuck: 5.75, wrap: 8.75, sea: 11.0, compare: 13.3 },
  captionMode: 'on',
  captionLook: { style: 'map', size: 58, y: 1392 },
  captions: [
    [0.15, 'Two neighbors, one bay.'],
    [1.97, 'India runs from the Himalaya'],
    [3.57, 'down to a tapering peninsula.'],
    [5.87, 'Bangladesh sits tucked'],
    [7.08, "into India's eastern side."],
    [8.87, 'India wraps around it'],
    [9.97, 'on three sides.'],
    [11.12, 'Only the south opens to the sea.'],
    [13.48, 'One peninsula, one river delta.']
  ]
}

// Soft lower band so the map-style captions stay readable over land and sea.
function captionShade(c){
  const g=c.createLinearGradient(0,1230,0,1600)
  g.addColorStop(0,'#03152100'); g.addColorStop(.45,'#0315215c'); g.addColorStop(.72,'#03152166'); g.addColorStop(1,'#03152100')
  c.fillStyle=g; c.fillRect(0,1230,1080,370)
}

export default c =>
  reliefFilm(c, timeline, {
    detail: { file: 'southasia', bounds: [55, -14, 112, 54] },
    // [seconds | [event, offset], longitude, latitude, pixels per latitude degree, roll degrees]
    camera: [
      [0, 82.2, 19.55, 30.8, 4.0],
      [['zoom', -0.45], 82.3, 19.7, 32.2, 3.4],
      ['zoom', 82.7, 17.35, 38.6, -1.8],
      [['zoom', 1.5], 82.65, 17.25, 39.4, 0.4],
      [['zoom', 2.7], 82.75, 17.2, 38.8, 1.3],
      [['tuck', -0.9], 83.3, 18.0, 49.0, 0.8],
      ['tuck', 88.9, 22.3, 132.0, -2.0],
      [['tuck', 0.65], 89.8, 22.68, 177.0, -1.0],
      [['tuck', 1.45], 89.8, 22.68, 177.0, -0.6],
      [['wrap', -0.35], 89.7, 22.6, 174.0, -0.4],
      ['wrap', 89.35, 22.45, 156.0, 0.3],
      [['wrap', 1.3], 89.05, 22.3, 136.0, 1.0],
      [['sea', -0.35], 89.4, 21.9, 132.0, 1.3],
      ['sea', 89.6, 21.4, 132.0, 1.6],
      [['sea', 1.4], 89.75, 21.0, 128.0, 1.0],
      [['compare', -0.5], 88.6, 20.4, 112.0, 0.8],
      ['compare', 84.0, 17.9, 56.0, 1.6],
      [['compare', 0.9], 82.85, 17.42, 40.5, 1.2],
      [17, 82.6, 17.5, 37.3, 0.6]
    ],
    layers: [
      { kind: 'custom', at: 0.1, paint: c => captionShade(c) },
      { kind: 'ribbon', xy: [531, 652], text: ['Two neighbors', 'one bay'], end: 'zoom', size: 68 },
      { kind: 'arrow', from: [82.3, 26.2], to: [88.3, 14.8], at: 0.25, draw: 1.25, end: 'zoom' },
      { kind: 'region', id: 'IND', color: '#127ce6', at: 'zoom', opacity: 0.6 },
      { kind: 'label', geo: [79.2, 22.6], text: 'INDIA', at: ['zoom', 0.55], end: ['tuck', -0.5], size: 62 },
      { kind: 'region', id: 'BGD', color: '#ee313e', at: ['tuck', 0.12], opacity: 0.82 },
      { kind: 'pin', geo: [90.15, 23.7], text: 'Bangladesh', at: ['tuck', 0.55] },
      { kind: 'label', geo: [90.6, 19.5], text: 'Bay of Bengal', at: ['sea', 0.1], end: ['compare', -0.25], size: 44 },
      { kind: 'label', geo: [79.2, 22.6], text: 'INDIA', at: ['compare', 0.55], size: 62 }
    ]
  })
