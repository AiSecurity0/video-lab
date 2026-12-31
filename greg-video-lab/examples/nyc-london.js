// New York → London: the great-circle route across the Atlantic (schematic).
// Map: Natural Earth II base (world.jpg); route/distance illustrative, not navigation data.
import { reliefFilm } from '../styles/relief-map/scene.js'

const ny = [-74.006, 40.7128]
const ldn = [-0.1276, 51.5072]
// Great-circle points between the two cities (slerp, 25 vertices); bows north to ~53.8°N near 24°W.
const arc = [
  ny, [-71.82, 42.0], [-69.54, 43.24], [-67.17, 44.44], [-64.7, 45.59], [-62.13, 46.68],
  [-59.46, 47.71], [-56.68, 48.67], [-53.8, 49.57], [-50.82, 50.39], [-47.74, 51.14],
  [-44.56, 51.8], [-41.29, 52.37], [-37.94, 52.85], [-34.53, 53.23], [-31.07, 53.52],
  [-27.56, 53.7], [-24.03, 53.78], [-20.5, 53.76], [-16.98, 53.63], [-13.49, 53.4],
  [-10.05, 53.07], [-6.67, 52.64], [-3.36, 52.12], ldn
]

export const timeline = {
  duration: 18.0,
  events: { flat: 2.65, arc: 5.21, distance: 10.01, arrive: 14.16 },
  captionMode: 'on',
  captionLook: { style: 'map', size: 58, y: 1392 },
  captions: [
    [0.15, 'New York to London:'],
    [1.5, 'across one ocean.'],
    [2.69, 'On a flat map,'],
    [3.72, 'a straight line looks shortest.'],
    [5.25, 'But Earth is a sphere,'],
    [6.98, 'so the shortest route'],
    [8.36, 'bows north,'],
    [9.05, 'along the great circle.'],
    [10.05, 'About 5,570 kilometers'],
    [12.5, 'from city to city.'],
    [14.2, 'One route, across the Atlantic.']
  ]
}

// Soft lower band so the map-style captions stay readable over ocean and land.
function captionShade(c) {
  const g = c.createLinearGradient(0, 1230, 0, 1600)
  g.addColorStop(0, '#03152100'); g.addColorStop(.45, '#0315215c'); g.addColorStop(.72, '#03152166'); g.addColorStop(1, '#03152100')
  c.fillStyle = g; c.fillRect(0, 1230, 1080, 370)
}

export default c =>
  reliefFilm(c, timeline, {
    // [seconds | [event, offset], longitude, latitude, pixels per latitude degree, roll degrees]
    camera: [
      [0, -36.2, 20.25, 14.6, 4.0],
      [['flat', 0], -36.8, 23.25, 15.3, 2.7],
      [['flat', 1.6], -37.0, 24.46, 15.6, 1.9],
      [['arc', 0], -37.0, 24.46, 15.6, 1.5],
      [['arc', 2.6], -37.2, 26.0, 16.0, -1.4],
      [['distance', 0], -37.2, 26.0, 16.0, -0.8],
      [['distance', 1.3], -37.2, 25.62, 15.9, 0.3],
      [['arrive', 0], -36.9, 23.66, 15.4, 0.8],
      [18.0, -36.4, 20.69, 14.7, 0.3]
    ],
    layers: [
      { kind: 'custom', at: 0.1, paint: c => captionShade(c) },
      { kind: 'ribbon', xy: [531, 405], text: ['Across one', 'ocean'], end: ['flat', -0.1], size: 72 },
      { kind: 'arrow', from: [-63, 22], to: [-50, 28], at: 0.35, draw: 1.0, end: ['flat', -0.15] },
      { kind: 'label', geo: [-36, 33], text: 'Atlantic Ocean', at: 0.55, size: 42 },
      { kind: 'pin', geo: ny, text: 'New York', at: 0.85 },
      { kind: 'pin', geo: ldn, text: 'London', at: 1.3 },
      { kind: 'route', path: [ny, ldn], at: 'flat', draw: 0.95, end: ['arc', 0.85], color: '#ffffff', width: 8 },
      { kind: 'route', path: arc, at: 'arc', draw: 2.9 },
      { kind: 'ribbon', xy: [531, 1010], text: ['5,570 km', 'city to city'], at: 'distance', end: ['arrive', 0.05], size: 78 }
    ]
  })
