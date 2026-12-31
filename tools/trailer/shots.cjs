// The trailer, shot by shot. Everything is real gameplay: the game itself is stepped frame by frame and photographed.
// at: where the rider starts [x,y]; to: where they are heading; v: speed m/s; pre: seconds to run before recording
// cam(t 0..1): [forward, left, up,  lookForward, lookLeft, lookUp,  fov] relative to the rider
const mix = (a, b, e = t => t * t * (3 - 2 * t)) => t => a.map((v, i) => v + (b[i] - v) * e(t)), lin = t => t;
const food = { box: 'foodbox', brand: 'Busog', bagC: '#c8202b', bagC2: '#ffc629', shirt: '#c8202b', shirt2: '#ffc629', helmetC: '#c8202b', passenger: 0 }, ride = { box: 0, passenger: 1, pShirt: '#7fb2d6', shirt: '#0d7f74', helmetC: '#0d7f74' };
module.exports = [
  { id: 'a_wake', n: 75, area: 'espana', hour: 5.7, act: 'wake', home: [0, 0], lv: 1, look: food, from: .95 },
  { id: 'b_start', n: 60, area: 'espana', hour: 6.3, at: [-300, 300], to: [500, -300], v: 9, pre: 0, hold: .55, look: food, cam: mix([2.7, 1.0, .42, .1, 0, .72, 38], [1.9, 1.25, .5, -.1, 0, .8, 44], lin) },
  { id: 'c_espana', n: 75, area: 'espana', hour: 8, street: 'España', v: 12.5, pre: 5.5, seed: 33, lane: .43, jeep: 1, look: food, cam: mix([-5, -.8, 1.5, 12, 1.8, 1.7, 56], [-4.4, -1.2, 1, 12, 1.3, 1.8, 58], lin) },
  { id: 'd_offer', n: 75, area: 'espana', hour: 10.5, at: [300, 300], to: [-300, 700], v: 9, pre: 4, look: food, hud: 1, offer: [.25, 1.55] },
  { id: 'e_pickup', n: 45, area: 'espana', hour: 11.5, act: 'pickup', home: [700, -200], look: food, from: 4.75, d: { label: '', brand: 'Busog', c: '#c8202b', shirt: '#e0b13c' } },
  { id: 'f_handover', n: 45, area: 'espana', hour: 12.4, act: 'handover', home: [700, -200], look: food, from: 2.65, d: { label: '', brand: 'Busog', c: '#c8202b', mood: 'great', shirt: '#7fb2d6' } },
  { id: 'g_board', n: 60, area: 'espana', hour: 15.5, act: 'board', home: [-600, 500], look: { ...ride, passenger: 0 }, from: 4.0, d: { label: '', shirt: '#d98aa6' } },
  { id: 'h_pov', n: 45, area: 'quiapo', hour: 17.2, at: [0, 0], to: [700, 500], v: 11, pre: 6, look: ride, view: 4 },
  { id: 'i_rain', n: 45, area: 'manila', hour: 17.9, wx: 3, at: [200, 200], to: [-300, 700], v: 10, pre: 5, look: ride, cam: mix([4.6, 1.5, .7, 0, 0, 1.05, 42], [5.4, -.6, .8, 0, 0, 1.1, 40]) },
  { id: 'j_check', n: 30, area: 'espana', hour: 18.4, act: 'officer', home: [0, 700], look: ride, from: 1.55, d: { cop: 1 } },
  { id: 'k_crash', n: 45, area: 'espana', hour: 16.4, act: 'crash', home: [0, 700], look: food, from: .6, d: { label: '' } },
  { id: 'l_eat', n: 45, area: 'espana', hour: 19, act: 'eat', home: [0, 0], look: food, from: 2.25, d: { label: '', name: 'Karinderya ni Aling Nena', dish: 'Tapsilog', when: 'night', menu: [['Lugaw na may itlog', 45], ['Tapsilog', 95], ['Adobo, gulay, unli rice', 120], ['Pares overload', 130]] } },
  { id: 'm_night', n: 60, area: 'makati', hour: 19.6, deck: 1, seed: 21, v: 17, pre: 4, look: ride, cam: mix([-6, .6, 1.5, 12, 0, 1.6, 58], [-10, 2.4, 4.2, 14, 0, 1.2, 60]) },
  { id: 'n_bad', n: 45, area: 'espana', hour: 21, act: 'home', home: [0, 0], lv: 1, look: food, from: 10.4, d: { mood: 'bad' } },
  { id: 'o_great', n: 60, area: 'espana', hour: 21, act: 'home', home: [0, 0], lv: 1, look: food, from: 5.5, d: { mood: 'great' } },
  { id: 'p_end', n: 90, area: 'espana', hour: 18.15, street: 'España', v: 0, pre: 3, wet: 1, look: food, cam: mix([3.3, 1.9, .62, 0, .55, .95, 40], [2.9, 2.3, .7, 0, .55, 1.0, 38], lin) },
];
