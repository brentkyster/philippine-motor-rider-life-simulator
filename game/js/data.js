// Economy, shop catalogue, ranks, quests. Prices follow 2026 Philippine price ranges by class; brands are fictional.
export const APPS = {
  food: { id: 'food', name: 'Busog', tag: 'Food delivery', line: 'Mainit pa, nandiyan na.', c: '#e0322b', c2: '#fff1d6', ink: '#fff', dark: '#8f1512' },
  ride: { id: 'ride', name: 'Hatid', tag: 'Motorcycle taxi', line: 'Sakay na, sagot ka namin.', c: '#00796f', c2: '#ffd92e', ink: '#fff', dark: '#004b46' },
  mission: { id: 'mission', name: 'Misyon', tag: 'Kuwento', line: '', c: '#b8257d', c2: '#ffe3f2', ink: '#fff', dark: '#6d0f47' },
};
// 1 metre ridden counts as 3 for fares, so a trip across the 3 km map pays like a normal city trip.
export const KM = 3;
export const COMMISSION = .18;
// Motorcycle-taxi matrix from the DOTr pilot: Metro Manila P50/2km, +P10/km to 7km, +P15 beyond. Metro Cebu P20/1km, +P16 to 8km, +P20 beyond.
export function rideFare(km, cebu) { return Math.round(cebu ? 20 + 16 * Math.max(0, Math.min(km, 8) - 1) + 20 * Math.max(0, km - 8) : 50 + 10 * Math.max(0, Math.min(km, 7) - 2) + 15 * Math.max(0, km - 7)); }
// GrabFood riders in Metro Manila reported a P45 base (Inquirer, 2023); the P7/km is from the same report. No official 2026 figure exists.
export const foodPay = km => Math.round(45 + 7 * km);
export const SURGE_MAX = 1.5; // the pilot matrix allows at most 1.5x
export const GAS_PRICE = 69.5; // most common RON 91 price in Metro Manila, week of 22 Dec 2026 (DOE station checks)
export const LPK = .019; // litres per km for a 110-125 cc bike, about 53 km/L
export const KWH = 15.59; // Meralco household rate, Dec 2026

export const BIKES = [
  { id: 'alon', n: 'Alon 110', d: 'Segunda manong underbone. Matipid, matibay, pamana ni Tatay.', price: 32000, vmax: 23, acc: 2.7, brake: 6, grip: 7.2, tank: 4.2, eco: 1, comfort: 1, paint: '#c8202b' },
  { id: 'munti', n: 'Munti 110', d: 'Magaan na scooter. Madaling isingit.', price: 72400, vmax: 23, acc: 2.9, brake: 6.4, grip: 7.6, tank: 4.2, eco: .95, comfort: 1.1, paint: '#18a3b8' },
  { id: 'ekuryente', n: 'E-Kidlat', d: 'De-kuryente. Walang gasolina, sa bahay ang charge.', price: 68000, vmax: 17.5, acc: 3.6, brake: 6.4, grip: 7.4, tank: 2.5, eco: 1.7, comfort: 1.1, ev: 1, paint: '#e8e8e4' },
  { id: 'klik', n: 'Klik 125i', d: 'Paborito ng mga rider. Balanse ang lahat.', price: 82400, vmax: 26, acc: 3.3, brake: 7, grip: 7.9, tank: 5.5, eco: .95, comfort: 1.2, paint: '#d3222a' },
  { id: 'bilis', n: 'Bilis R150', d: 'Sport underbone. Ang bilis, pero matigas ang upo.', price: 121900, vmax: 34, acc: 4.6, brake: 7.8, grip: 8.6, tank: 4, eco: 1.2, comfort: .85, paint: '#1d56c4' },
  { id: 'maxi', n: 'Klasiko 150', d: 'Malapad, malambot, mahal ng pasahero.', price: 155900, vmax: 30, acc: 3.8, brake: 7.9, grip: 8.4, tank: 7.1, eco: 1.1, comfort: 1.5, paint: '#2a2f36' },
];
export const PAINTS = [['Jeepney red', '#c8202b'], ['Mangga', '#f5b81c'], ['Dagat', '#1487b8'], ['Dahon', '#1f8a4c'], ['Bougainvillea', '#c22c86'], ['Kahel', '#ee6a1f'], ['Asul', '#1d56c4'], ['Puti', '#ececea'], ['Uling', '#24272c'], ['Ube', '#6b3fa0']];
export const UPG = [
  { id: 'engine', n: 'Makina', d: 'Porting, bagong CVT belt, tune-up', cost: [1800, 4500, 9800], fx: 'Bilis at arangkada +8% bawat level' },
  { id: 'brake', n: 'Preno', d: 'Brake pads, braided hose, ABS kit', cost: [900, 2600, 7200], fx: 'Lakas ng preno +10%' },
  { id: 'tire', n: 'Gulong', d: 'Makapit na goma, kahit basa', cost: [1600, 3400, 6000], fx: 'Kapit +7%, mas bihirang ma-flat' },
  { id: 'susp', n: 'Suspension', d: 'Gas shock para sa lubak', cost: [2200, 5200], fx: 'Komportable ang pasahero at ang sabaw' },
  { id: 'tank', n: 'Fuel system', d: 'FI cleaning at tipid setting', cost: [1200, 3000], fx: 'Tipid sa gas 12%' },
  { id: 'led', n: 'LED headlight', d: 'Malinaw sa gabi at ulan', cost: [850], fx: 'Mas maliwanag ang daan' },
];
// slot items: [id, name, price, colours, stats]
export const WEAR = {
  helmet: [['h0', 'Helmet ng app', 0, { helmetC: 'app', helmet2: 'app2' }, { safe: 2 }], ['h1', 'Full-face, puti', 2400, { helmetC: '#f3f3f1', helmet2: '#c8202b' }, { safe: 3 }], ['h2', 'Modular, itim', 4200, { helmetC: '#1d1f23', helmet2: '#f5b81c' }, { safe: 4, style: 1 }], ['h3', 'Barako graphics', 6800, { helmetC: '#c8202b', helmet2: '#f5b81c' }, { safe: 4, style: 2 }], ['h4', 'Carbon race', 14500, { helmetC: '#33373d', helmet2: '#18a3b8' }, { safe: 5, style: 3 }], ['h5', 'Bougainvillea', 5200, { helmetC: '#c22c86', helmet2: '#ffffff' }, { safe: 4, style: 2 }]],
  shirt: [['s0', 'Uniporme ng app', 0, { shirt: 'app', shirt2: 'app2' }, {}], ['s1', 'Sando at arm sleeves', 280, { shirt: '#f4f2ea', shirt2: '#2b4d86' }, { cool: 1 }], ['s2', 'Basketball jersey', 550, { shirt: '#f5b81c', shirt2: '#1d56c4' }, { cool: 1, style: 1 }], ['s3', 'Long-sleeve riding jersey', 950, { shirt: '#1487b8', shirt2: '#e9f4f8' }, { cool: 1, style: 1 }], ['s4', 'Denim jacket', 1600, { shirt: '#3d618c', shirt2: '#c98a3c' }, { style: 2 }], ['s5', 'Mesh armor jacket', 4800, { shirt: '#2a2d33', shirt2: '#ee6a1f' }, { safe: 2, style: 2 }], ['s6', 'Barong na pang-rider', 3900, { shirt: '#efe4c8', shirt2: '#c9b27a' }, { style: 3, cool: 1 }], ['s7', 'Leather racer', 9800, { shirt: '#c8202b', shirt2: '#f3f3f1' }, { safe: 3, style: 4 }]],
  pants: [['p0', 'Maong', 0, { pants: '#33496b' }, {}], ['p1', 'Cargo', 750, { pants: '#6b6447' }, { style: 1 }], ['p2', 'Jogger', 520, { pants: '#23262b' }, { cool: 1 }], ['p3', 'Riding pants na may pads', 3200, { pants: '#3a3d42' }, { safe: 2 }], ['p4', 'Puting maong', 1100, { pants: '#dcdad2' }, { style: 2 }]],
  shoe: [['f0', 'Lumang rubber shoes', 0, { shoe: '#d9d6cf' }, {}], ['f1', 'Running shoes', 1400, { shoe: '#ee6a1f' }, { style: 1 }], ['f2', 'High-cut', 2600, { shoe: '#c8202b' }, { style: 2 }], ['f3', 'Riding boots', 4900, { shoe: '#2b2320' }, { safe: 2, style: 1 }]],
  glove: [['g0', 'Walang gloves', 0, { glove: null }, {}], ['g1', 'Half-finger gloves', 350, { glove: '#1c1d20' }, { safe: 1 }], ['g2', 'Armored gloves', 1500, { glove: '#c8202b' }, { safe: 2, style: 1 }]],
};
export const SLOT = { helmet: 'Helmet', shirt: 'Pantaas', pants: 'Pantalon', shoe: 'Sapatos', glove: 'Gloves' };
export const GEAR = [
  ['kapote', 'Kapote', 450, 'Tuyo ka kahit umuulan. Hindi ka agad napapagod sa ulan.'], ['box', 'Hard top box', 2800, 'Dalawang order nang sabay at mas ligtas ang sabaw.'], ['holder', 'Waterproof phone holder', 480, 'Mas mahabang oras bago mawala ang booking.'], ['tools', 'Tool kit at patches', 900, 'Ikaw na ang mag-tapal ng flat. Libre.'], ['dashcam', 'Helmet cam', 3200, 'Ebidensya sa huli, reklamo at aksidente.'], ['thermos', 'Tumbler na may yelo', 380, 'Mas mabagal mapagod sa init.'], ['aid', 'First aid kit', 650, 'Mas mura ang gamot, at makakatulong ka sa kalsada.'], ['phone', 'Bagong cellphone', 8900, 'Mas mabilis ang app: mas maraming booking, mas malapit.'], ['insure', 'Accident insurance', 1500, 'Sagot ang 70% ng gastos sa ospital.'],
];
export const BIZ = [
  ['load', 'Load at e-wallet kiosk', 8500, 190, 'Pa-load, cash in, cash out'], ['pisowifi', 'Piso WiFi', 12000, 270, 'Barya-barya pero tuloy-tuloy'], ['sari', 'Sari-sari store', 18000, 420, 'Bantay si Nanay'], ['ihaw', 'Ihawan sa kanto', 24000, 620, 'Isaw, betamax, barbecue'], ['ukay', 'Ukay-ukay', 32000, 800, 'Bagong bulto tuwing Sabado'], ['vulcan', 'Vulcanizing shop', 48000, 1250, 'Libre ang ayos ng motor mo'], ['karinderya', 'Carinderia', 85000, 2250, 'Libre ang kain mo'], ['wash', 'Motor wash', 62000, 1500, 'Paborito ng mga kapwa rider'], ['laundry', 'Laundry shop', 260000, 7000, 'Self-service, bukas 24 oras'], ['fleet', 'Rider fleet (3 motor)', 240000, 6600, 'Boundary mula sa tatlong rider'], ['apartment', 'Paupahan', 1200000, 30000, 'Anim na pinto, laging puno'],
];
export const HOMES = [
  ['bed', 'Bedspace', 0, 120, 70, 'Anim kayo sa kwarto. Isang electric fan.'], ['kwarto', 'Solo na kwarto', 15000, 250, 85, 'May sariling pinto at rice cooker.'], ['apart', 'Studio apartment', 39000, 430, 95, 'May parking sa loob.'], ['row', 'Row house', 850000, 0, 100, 'Sariling titulo. Wala nang upa.'], ['bungalow', 'Bungalow na may bakuran', 2200000, 0, 110, 'Pwedeng tumira ang buong pamilya.'], ['condo', 'Condo unit', 3600000, 0, 120, 'May view ng buong lungsod.'], ['mansion', 'Dalawang palapag na bahay', 6500000, 0, 130, 'Ang bahay na ipinangako mo kay Nanay.'],
];
export const RANKS = ['Bagito', 'Kaskasero-in-training', 'Suki ng kalsada', 'Kapatid sa manibela', 'Beterano', 'Hari ng shortcut', 'Alamat ng kanto', 'Bossing', 'Batikan', 'Legend ng pasada'];
export const rankXP = l => 120 * l * l + 80 * l;
export const QUESTS = [
  ['trips', 5, 'Tapusin ang 5 booking', 180], ['trips', 8, 'Tapusin ang 8 booking', 320], ['food', 3, '3 food delivery', 150], ['ride', 3, '3 pasahero', 150], ['five', 3, 'Makakuha ng 3 five-star', 170], ['tips', 100, 'Kumita ng ₱100 na tip', 120], ['rush', 3, '3 booking sa rush hour (7–9, 5–8)', 200], ['clean', 3, '3 booking na walang gasgas o huli', 190], ['km', 8, 'Bumiyahe ng 8 km sa mapa', 160], ['rain', 2, '2 booking habang umuulan', 220], ['night', 2, '2 booking pagkatapos ng 8 PM', 180], ['ontime', 4, '4 booking na on time', 190], ['kind', 1, 'Tumulong sa isang tao ngayong araw', 140],
];
export const NAMES = ['Jhen Ramos', 'Kuya Mark Dela Cruz', 'Ma\'am Liza Santos', 'Paolo Reyes', 'Trisha Garcia', 'Sir Noel Bautista', 'Aling Cora Mendoza', 'Dan Villanueva', 'Bea Aquino', 'Rico Torres', 'Joy Flores', 'Migs Castillo', 'Ate Weng Navarro', 'Gelo Domingo', 'Lola Remy Salazar', 'Carlo Pascual', 'Angel Soriano', 'Tito Boy Mercado', 'Kim Aguilar', 'Jepoy Rivera', 'Nurse Aila Cruz', 'Ma\'am Tess Lim', 'Ian Fernandez', 'Shai Gonzales', 'Atty. Roxas', 'Bok Manalo', 'Yna Tolentino', 'Kap. Ernie Dizon'];
export const EATS = [['Tubig at skyflakes', 25, 12, 3], ['Lugaw na may itlog', 45, 28, 5], ['Tapsilog', 95, 55, 9], ['Adobo, gulay, unli rice', 120, 80, 12], ['Pares overload', 130, 95, 15]];
export const SARI = [['Malamig na softdrinks', 25, 4, 7], ['3-in-1 na kape', 15, 2, 9], ['Energy drink', 35, 0, 16], ['Tinapay at mantika', 20, 12, 2]];

// Fictional chains, in the order of the storefront atlas (tex/food.webp). Dish: name, price, hunger, energy.
export const CHAINS = [
  { n: 'Manok Masaya', menu: [['2-pc Manok + Rice', 189, 78, 12], ['Manok at Spaghetti', 155, 66, 11], ['Bucket ng 6', 519, 100, 18], ['Buko Pie', 49, 16, 6]] },
  { n: 'Burger Barkada', menu: [['Barkada Burger', 89, 42, 8], ['Double Cheese', 135, 58, 10], ['Fries', 60, 20, 4], ['Coke Float', 55, 8, 10]] },
  { n: 'Inasal ni Toto', menu: [['Pecho Inasal', 179, 76, 12], ['Paa Inasal', 159, 72, 12], ['Unli Rice', 45, 30, 3], ['Halo-halo', 89, 20, 12]] },
  { n: 'Pizza Piyesta', menu: [['Hawaiian 10"', 269, 90, 14], ['Longganisa Pizza', 299, 95, 15], ['Baked Mac', 129, 52, 9], ['Wings 6 pcs', 219, 66, 11]] },
  { n: 'Goto Barako', menu: [['Goto Special', 85, 52, 10], ['Lugaw Itlog', 55, 36, 7], ['Tokwa\'t Baboy', 90, 34, 7], ['Tapsilog', 110, 64, 11]] },
  { n: 'Pansit House', menu: [['Beef Mami', 139, 60, 12], ['Siopao Asado', 65, 30, 6], ['Chao Fan', 99, 54, 8], ['Siomai 4 pcs', 60, 24, 5]] },
  { n: 'Kape Tala', menu: [['Kapeng Barako', 75, 4, 22], ['Spanish Latte', 130, 10, 24], ['Milk Tea', 99, 12, 14], ['Ube Cake', 145, 26, 9]] },
  { n: 'Tinapay ni Lola', menu: [['Pandesal 10s', 50, 34, 5], ['Ensaymada', 45, 20, 6], ['Ube Roll', 280, 50, 10], ['Birthday Cake', 650, 80, 16]] }];
// Karinderyas and street carts, by kind of stall
export const KAINAN = {
  k_lugaw: { n: ['Lugawan ni Ate Baby', 'Lugawan sa Kanto'], menu: [['Lugaw', 25, 24, 5], ['Lugaw na may itlog', 40, 32, 6], ['Goto', 55, 40, 8], ['Tokwa\'t baboy', 60, 26, 6]] },
  k_tapsi: { n: ['Tapsihan sa Kanto', 'Tapsihan ni Mang Romy'], menu: [['Tapsilog', 89, 60, 11], ['Longsilog', 79, 56, 10], ['Hotsilog', 65, 50, 9], ['Sinangag at itlog', 45, 36, 7]] },
  k_pansit: { n: ['Karinderya ni Aling Nena', 'Lutong Bahay ni Tita Cora'], menu: [['Adobo at kanin', 80, 62, 10], ['Sinigang na baboy', 95, 66, 12], ['Pinakbet at kanin', 65, 52, 9], ['Pansit canton', 50, 38, 7], ['Extra rice', 15, 14, 2]] },
  k_isaw: { n: ['Ihawan ni Kuya Dong', 'Isawan ni Kuya'], menu: [['Liempo at kanin', 110, 70, 12], ['Isaw, 5 tusok', 50, 20, 5], ['Barbecue, 3 tusok', 75, 34, 7], ['Betamax at adidas', 40, 18, 4]] },
  k_lechon: { n: ['Lechon Manok sa Kanto', 'Paresan ni Mang Rey'], menu: [['Pares at kanin', 90, 66, 12], ['Pares overload', 130, 88, 15], ['Lechon manok, kalahati', 160, 80, 13], ['Sisig at kanin', 99, 68, 11]] },
  c_fish: { n: ['Fishball ni Manong'], menu: [['Fishball, 10 piraso', 20, 12, 3], ['Kikiam, 5 piraso', 20, 13, 3], ['Kwek-kwek, 4 piraso', 25, 20, 4], ['Squidball, 5 piraso', 25, 14, 3], ['Palamig', 10, 2, 6]] },
  c_isaw: { n: ['Ihaw-ihaw ni Aling Tess'], menu: [['Isaw, 3 tusok', 30, 14, 4], ['Betamax, 3 tusok', 15, 10, 3], ['Adidas, 2 piraso', 30, 14, 4], ['Barbecue', 25, 13, 4]] },
  c_buko: { n: ['Buko Juice ni Mang Ben'], menu: [['Buko juice', 25, 5, 12], ['Buko, buo', 50, 12, 16], ['Sago\'t gulaman', 20, 5, 9]] },
  c_banana: { n: ['Banana Cue ni Aling Luz'], menu: [['Banana cue', 20, 20, 6], ['Turon', 20, 20, 6], ['Kamote cue', 20, 21, 6]] },
  c_mais: { n: ['Mais at Balut ni Mang Kardo'], menu: [['Mais', 30, 22, 5], ['Balut', 25, 20, 9], ['Penoy', 20, 16, 5], ['Mani', 20, 10, 4]] },
  c_sorb: { n: ['Sorbetes ni Manong'], menu: [['Sorbetes sa apa', 20, 7, 9], ['Sorbetes sa tinapay', 30, 16, 10]] },
};
