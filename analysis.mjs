import { label, number } from './csv.mjs';

function ringLocation(ring, x, y) {
    let inside = false;
    for (let i = 1; i < ring.length; i++) {
        const [ax, ay] = ring[i - 1];
        const [bx, by] = ring[i];
        const dx = bx - ax, dy = by - ay;
        if (Math.abs((x - ax) * dy - (y - ay) * dx) <= 1e-10 * Math.hypot(dx, dy) &&
            x >= Math.min(ax, bx) && x <= Math.max(ax, bx) &&
            y >= Math.min(ay, by) && y <= Math.max(ay, by)) return 'boundary';
        if ((ay > y) !== (by > y) && x < ax + (y - ay) * dx / dy) inside = !inside;
    }
    return inside ? 'inside' : 'outside';
}

function polygonLocation([shell, ...holes], x, y) {
    const outer = ringLocation(shell, x, y);
    if (outer !== 'inside') return outer;
    for (const hole of holes) {
        const inner = ringLocation(hole, x, y);
        if (inner === 'boundary') return inner;
        if (inner === 'inside') return 'outside';
    }
    return 'inside';
}

function validRing(ring) {
    return Array.isArray(ring) && ring.length >= 4 &&
        ring.every(point => Array.isArray(point) && Number.isFinite(point[0]) && Number.isFinite(point[1]) &&
            Math.abs(point[0]) <= 180 && Math.abs(point[1]) <= 90) &&
        ring[0][0] === ring.at(-1)[0] && ring[0][1] === ring.at(-1)[1];
}

export function analyze(input, data) {
    if (data?.type !== 'FeatureCollection' || !Array.isArray(data.features)) throw new Error('Se requiere un GeoJSON FeatureCollection.');
    const parcels = new Map();
    for (const feature of data.features) {
        const id = String(feature?.properties?.parcela ?? feature?.properties?.parcel_id ?? '').trim();
        const type = feature?.geometry?.type;
        const coordinates = feature?.geometry?.coordinates;
        const polygons = type === 'Polygon' ? [coordinates] : type === 'MultiPolygon' ? coordinates : null;
        if (!id || parcels.has(id) || !Array.isArray(polygons) || !polygons.length ||
            !polygons.every(polygon => Array.isArray(polygon) && polygon.length && polygon.every(validRing))) {
            throw new Error('Parcela sin identificador único o con geometría inválida: ' + (id || 'sin código'));
        }
        parcels.set(id, polygons);
    }
    const rows = input.map((row, i) => {
        const id = label(row, 'parcela', i);
        const evidence = label(row, 'evidencia', i);
        const longitude = number(row, 'longitud', i, { min: -180, max: 180 });
        const latitude = number(row, 'latitud', i, { min: -90, max: 90 });
        const positions = parcels.get(id)?.map(polygon => polygonLocation(polygon, longitude, latitude));
        let state = 'Parcela sin geometría';
        if (positions) {
            state = positions.includes('inside') ? 'Dentro' : positions.includes('boundary') ? 'En el límite' : 'Fuera';
        }
        return [id, evidence, longitude, latitude, state];
    });
    const inside = rows.filter(row => row[4] === 'Dentro').length;
    return { columns: ['Parcela', 'Evidencia', 'Longitud', 'Latitud', 'Resultado'],
        rows, summary: inside + ' de ' + rows.length + ' evidencias dentro de la parcela indicada' };
}
