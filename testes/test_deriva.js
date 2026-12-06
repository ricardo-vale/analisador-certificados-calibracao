// Testa as funções de cálculo da página contra os gabaritos. Uso: node test_deriva.js <pagina.html> <gabarito_deriva.csv> <gabarito.csv>
const fs=require('fs'), vm=require('vm');
const [html, gabD, gab4] = process.argv.slice(2);
const src = fs.readFileSync(html,'utf8');
const calc = src.match(/<script id="calc">([\s\S]*?)<\/script>/)[1];
const ctx = {console}; vm.createContext(ctx); vm.runInContext(calc + "\n;this.R={derivaEn,avisoEncontrado,avaliar,limites,PARES,EX};", ctx);
const {derivaEn, avisoEncontrado, avaliar, limites, PARES, EX} = ctx.R;
const csv = f => { const L=fs.readFileSync(f,'utf8').replace(/^﻿/,'').trim().split(/\r?\n/); const h=L[0].split(';');
  return L.slice(1).map(l=>{ const c=[]; let cur='',q=false; for(const ch of l){ if(ch=='"'){q=!q;continue;} if(ch==';'&&!q){c.push(cur);cur='';} else cur+=ch;} c.push(cur); return Object.fromEntries(h.map((k,i)=>[k,c[i]])); }); };
const br = (x,d) => x.toFixed(d).replace('.',',');
const g = x => String(+x).replace('.',',');
let ok=0, fail=0;
const chk = (id, campo, got, exp) => { if(String(got)===String(exp)) ok++; else { fail++; console.log(`FALHA ${id} ${campo}: obtido [${got}] esperado [${exp}]`);} };
for(const G of csv(gabD)){
  const P = PARES.find(p=>p.nome===G.par); if(!P){ fail++; console.log('par ausente', G.par); continue; }
  const d = derivaEn(P.ant, P.atu), a = avaliar(P.atu, P.atu.tipo);
  const calcL = d.linhas.filter(l=>l.calc);
  chk(G.par,'status', d.status, G.status_deriva);
  chk(G.par,'pontos_alerta', calcL.filter(l=>l.alerta).map(l=>g(l.nominal)).join(' ')||'nenhum', G.pontos_alerta);
  chk(G.par,'En_max', calcL.length ? br(Math.max(...calcL.map(l=>Math.max(Math.abs(l.Enc),Math.abs(l.End)))),3) : '–', G.En_max);
  chk(G.par,'pontos_calculados', calcL.map(l=>g(l.nominal)).join(' ')||'nenhum', G.pontos_calculados);
  chk(G.par,'pontos_nao_calculados', d.linhas.filter(l=>!l.calc).map(l=>`${g(l.nominal)} (${l.motivo})`).join('; ')||'nenhum', G.pontos_nao_calculados);
  chk(G.par,'pontos_excluidos', d.exclA ? `anterior: ${d.exclA.map(g).join(' ')||'nenhum'} | atual: ${d.exclB.map(g).join(' ')||'nenhum'}` : '–', G.pontos_excluidos);
  chk(G.par,'motivo', d.motivo||'–', G.motivo);
  const av = [...d.avisos]; const ae = avisoEncontrado(P.atu, a.limE); if(ae && d.exclA) av.push(ae.texto);
  chk(G.par,'avisos', av.sort().join('; ')||'nenhum', G.avisos==='nenhum'?'nenhum':G.avisos.split('; ').sort().join('; '));
  chk(G.par,'parecer_atual', a.parecer, G.parecer_atual);
}
for(const G of csv(gab4)){
  const e = EX.find(x=>x.cert===G.certificado); const a = avaliar(e, e.tipo);
  chk(G.certificado,'parecer', a.parecer.startsWith('PENDENTE')?'PENDENTE':a.parecer, G.parecer.startsWith('PENDENTE')?'PENDENTE':G.parecer);
  chk(G.certificado,'erro_max', +a.Emax.toFixed(4), +G.erro_max); chk(G.certificado,'U_max', +a.Umax.toFixed(4), +G.U_max);
}
console.log(`${ok} verificações ok, ${fail} falhas`); process.exit(fail?1:0);
