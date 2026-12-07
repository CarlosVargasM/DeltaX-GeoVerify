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

// Local planar distance approximation for small agricultural parcels, not a survey.
function boundaryDistance(polygons,lon,lat) {
    const mx=111195*Math.cos(lat*Math.PI/180),my=111195;
    let minimum=Infinity;
    for(const polygon of polygons) for(const ring of polygon) for(let j=1;j<ring.length;j++){
        const [a,b]=[ring[j-1],ring[j]];
        if(Math.abs(a[0]-b[0])>=180 || [a,b].some(p=>Math.abs(p[0]-lon)>0.5||Math.abs(p[1]-lat)>0.5)) return null;
        const x=(a[0]-lon)*mx,y=(a[1]-lat)*my,dx=(b[0]-a[0])*mx,dy=(b[1]-a[1])*my;
        const length=dx*dx+dy*dy;
        const t=length?Math.max(0,Math.min(1,-(x*dx+y*dy)/length)):0;
        minimum=Math.min(minimum,Math.hypot(x+t*dx,y+t*dy));
    }
    return Number.isFinite(minimum)?minimum:null;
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
    const identities=new Set();
    const rows = input.map((row, i) => {
        const id = label(row, 'parcela', i);
        const evidence = label(row, 'evidencia', i);
        const key=JSON.stringify([id,evidence]);
        if(identities.has(key))throw Error('Evidencia repetida: '+evidence);
        identities.add(key);
        const longitude = number(row, 'longitud', i, { min: -180, max: 180 });
        const latitude = number(row, 'latitud', i, { min: -90, max: 90 });
        const positions = parcels.get(id)?.map(polygon => polygonLocation(polygon, longitude, latitude));
        let state = 'Parcela sin geometría';
        if (positions) {
            state = positions.includes('inside') ? 'Dentro' : positions.includes('boundary') ? 'En el límite' : 'Fuera';
        }
        const accuracy=row.precision_m==null||row.precision_m===''?null:number(row,'precision_m',i);
        const distance=positions?boundaryDistance(parcels.get(id),longitude,latitude):null;
        const review=!positions?'Sin geometría':accuracy===null?'Precisión no informada':distance===null?'Distancia no evaluable':distance<=accuracy?'Revisar: margen GPS alcanza límite':'Margen GPS declarado no alcanza límite';
        return [id, evidence, longitude, latitude, state,accuracy??'',distance??'',review];
    });
    const inside = rows.filter(row => row[4] === 'Dentro').length;
    return { columns: ['Parcela', 'Evidencia', 'Longitud', 'Latitud', 'Resultado', 'Precisión GPS declarada (m)', 'Distancia aproximada al límite (m)', 'Revisión de incertidumbre'],
        rows, summary: inside + ' de ' + rows.length + ' evidencias dentro de la parcela indicada' };
}
