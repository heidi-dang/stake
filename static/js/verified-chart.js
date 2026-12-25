"use strict";
// Read-only chart transforms. No simulation or external connections.
const VerifiedChart = (() => {
  function series(result) {
    if (!result || !Array.isArray(result.equity_curve) || !result.equity_curve.length ||
        result.equity_curve.length > 10001) throw Error("Invalid verified trace");
    let peak = -Infinity, trough = Infinity, worst = 0, wins = 0, losses = 0;
    const points = result.equity_curve.map((p, i) => {
      if (!p || p.time !== i || typeof p.value !== "string" || !/^\d+$/.test(p.value))
        throw Error("Invalid chart point");
      const balance = Number(p.value);
      if (!Number.isSafeInteger(balance) || balance > 1000000000) throw Error("Invalid balance");
      if (i) {
        const delta = balance - Number(result.equity_curve[i-1].value);
        if (delta === 1) wins++;
        else if (delta === -1) losses++;
        else throw Error("Invalid chart settlement");
      }
      peak = Math.max(peak, balance);
      trough = Math.min(trough, balance);
      const drawdown = peak - balance;
      worst = Math.max(worst, drawdown);
      return {event:i, balance, peak, drawdown};
    });
    if (wins !== result.wins || losses !== result.losses ||
        points[0].balance !== Number(result.starting_balance) ||
        points.at(-1).balance !== Number(result.final_balance) ||
        peak !== Number(result.peak_balance) || worst !== Number(result.worst_drawdown_vu))
      throw Error("Chart does not reconcile");
    return {points, peak, trough, worst};
  }

  // Keep real points, including both endpoints and every bucket's balance
  // and drawdown extrema. No interpolation or fabricated sample values.
  function sample(points, first, last, buckets=100) {
    if (!Array.isArray(points) || !Number.isInteger(first) || !Number.isInteger(last) ||
        first < 0 || last < first || last >= points.length ||
        !Number.isInteger(buckets) || buckets < 1 || buckets > 1000) throw Error("Invalid chart range");
    const size = Math.max(1, Math.ceil((last-first+1)/buckets));
    const selected = new Set([first,last]);
    for (let i=first; i<=last; i+=size) {
      const end=Math.min(last,i+size-1);
      let lo=i,hi=i,ddLo=i,ddHi=i;
      for (let k=i+1;k<=end;k++) {
        if (points[k].balance < points[lo].balance) lo=k;
        if (points[k].balance > points[hi].balance) hi=k;
        if (points[k].drawdown < points[ddLo].drawdown) ddLo=k;
        if (points[k].drawdown > points[ddHi].drawdown) ddHi=k;
      }
      [i,end,lo,hi,ddLo,ddHi].forEach(k=>selected.add(k));
    }
    return [...selected].sort((a,b)=>a-b).map(i=>points[i]);
  }
  return {series,sample};
})();
if (typeof module !== "undefined") module.exports = VerifiedChart;
