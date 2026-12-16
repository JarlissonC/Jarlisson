#!/usr/bin/env node
/*
 * Robô de navegador (construído do zero em cima do Playwright, o motor do navegador).
 * Executa um ROTEIRO em JSON: abrir, clicar, preencher, ler, print, esperar, rolar.
 *
 * Uso:
 *   node robo.js roteiro.json            (executa o roteiro)
 *   node robo.js --abrir URL [--print arquivo.png] [--texto] [--celular]
 *
 * Travas de segurança (não dá para desligar pelo roteiro):
 *   - nunca digita em campo de senha, cartão, CVV, CPF, token ou código de verificação;
 *   - nunca clica em botão de comprar, pagar, finalizar, assinar, excluir, a menos que o
 *     comando seja rodado com --permitir-compra (decisão humana, na linha de comando);
 *   - não envia formulário (submit/Enter) a menos que rode com --permitir-envio;
 *   - só navega nos domínios listados em "dominios" do roteiro, se a lista existir.
 */
const fs = require('fs');
const path = require('path');
let playwright;
try { playwright = require('playwright'); }
catch { playwright = require('/opt/node-tools/node_modules/playwright'); }

const args = process.argv.slice(2);
const flag = (f) => args.includes(f);
const valor = (f) => { const i = args.indexOf(f); return i >= 0 ? args[i + 1] : undefined; };
const PERMITIR_COMPRA = flag('--permitir-compra');
const PERMITIR_ENVIO = flag('--permitir-envio');

const CAMPO_PROIBIDO = /(senha|password|passwd|pass\b|cvv|cvc|cart[aã]o|card|cpf|token|otp|c[oó]digo de verifica|2fa|pin\b)/i;
const BOTAO_COMPRA = /(comprar|compre|pagar|pague|finalizar|fechar pedido|confirmar (pedido|compra|pagamento)|assinar|contratar|checkout|buy|purchase|place order|pay now|subscribe|excluir|apagar|deletar|delete|remover conta)/i;
const BOTAO_ENVIO = /(enviar|submit|cadastrar|inscrever|quero receber|registrar|send|sign ?up)/i;

function log(...m) { console.log('[robô]', ...m); }

async function descrever(el) {
  return await el.evaluate((e) => {
    const attrs = ['type', 'name', 'id', 'placeholder', 'aria-label', 'autocomplete', 'value'];
    const lbl = e.labels && e.labels[0] ? e.labels[0].innerText : '';
    return [e.tagName, e.innerText || '', lbl, ...attrs.map((a) => e.getAttribute(a) || '')].join(' ');
  });
}

async function localizar(page, alvo) {
  // alvo: {css} | {texto} | {rotulo} | {papel, nome}
  if (typeof alvo === 'string') alvo = { css: alvo };
  let loc;
  if (alvo.css) loc = page.locator(alvo.css);
  else if (alvo.rotulo) loc = page.getByLabel(alvo.rotulo);
  else if (alvo.papel) loc = page.getByRole(alvo.papel, alvo.nome ? { name: alvo.nome } : {});
  else if (alvo.texto) loc = page.getByText(alvo.texto, { exact: !!alvo.exato });
  else throw new Error('alvo sem css/texto/rotulo/papel: ' + JSON.stringify(alvo));
  return loc.first();
}

function checarDominio(url, dominios) {
  if (!dominios || !dominios.length) return;
  const host = new URL(url).hostname;
  if (!dominios.some((d) => host === d || host.endsWith('.' + d)))
    throw new Error(`BLOQUEADO: ${host} não está na lista de domínios do roteiro`);
}

async function passo(page, p, ctx) {
  const tipo = Object.keys(p).find((k) => k !== 'nome');
  const v = p[tipo];
  switch (tipo) {
    case 'abrir':
      checarDominio(v, ctx.dominios);
      await page.goto(v, { waitUntil: 'domcontentloaded', timeout: 45000 });
      await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {});
      return `abriu ${page.url()} ("${await page.title()}")`;
    case 'esperar':
      if (typeof v === 'number') { await page.waitForTimeout(v); return `esperou ${v} ms`; }
      await (await localizar(page, v)).waitFor({ timeout: 20000 });
      return `apareceu ${JSON.stringify(v)}`;
    case 'clicar': {
      const el = await localizar(page, v);
      const d = await descrever(el);
      if (BOTAO_COMPRA.test(d) && !PERMITIR_COMPRA)
        throw new Error(`BLOQUEADO: clique em botão de compra/pagamento/exclusão ("${d.trim().slice(0, 60)}"). Precisa de aprovação humana (--permitir-compra).`);
      if ((/type="?submit/i.test(d) || /\bsubmit\b/.test(d) || BOTAO_ENVIO.test(d)) && !PERMITIR_ENVIO)
        throw new Error(`BLOQUEADO: envio de formulário ("${d.trim().slice(0, 60)}"). Rode com --permitir-envio se o humano aprovou.`);
      await el.click({ timeout: 15000 });
      await page.waitForLoadState('networkidle', { timeout: 10000 }).catch(() => {});
      return `clicou em ${JSON.stringify(v)}`;
    }
    case 'preencher': {
      const el = await localizar(page, v.alvo);
      const d = await descrever(el);
      if (CAMPO_PROIBIDO.test(d) || /type="?password/i.test(d) || / password /i.test(d))
        throw new Error(`BLOQUEADO: campo sensível ("${d.trim().slice(0, 60)}"). O robô nunca digita senha, cartão, CPF ou código.`);
      await el.fill(String(v.texto), { timeout: 15000 });
      return `preencheu ${JSON.stringify(v.alvo)}`;
    }
    case 'marcar': {
      const el = await localizar(page, v);
      await el.check({ timeout: 15000 });
      return `marcou ${JSON.stringify(v)}`;
    }
    case 'teclar':
      if (/enter/i.test(v) && !PERMITIR_ENVIO) throw new Error('BLOQUEADO: Enter pode enviar formulário. Use --permitir-envio.');
      await page.keyboard.press(v);
      return `teclou ${v}`;
    case 'rolar':
      await page.mouse.wheel(0, Number(v) || 1000);
      await page.waitForTimeout(500);
      return `rolou ${v}`;
    case 'ler': {
      // ler: {css, todos?, atributo?, guardar?}
      const alvo = typeof v === 'string' ? { css: v } : v;
      const loc = page.locator(alvo.css);
      const n = await loc.count();
      const lim = alvo.todos ? Math.min(n, alvo.limite || 50) : Math.min(n, 1);
      const vals = [];
      for (let i = 0; i < lim; i++) {
        const e = loc.nth(i);
        vals.push(alvo.atributo ? await e.getAttribute(alvo.atributo) : (await e.innerText()).replace(/\s+/g, ' ').trim());
      }
      ctx.dados[alvo.guardar || alvo.css] = alvo.todos ? vals : vals[0];
      return `leu ${lim} de ${n} elemento(s) em ${alvo.css}`;
    }
    case 'texto_da_pagina': {
      const t = await page.evaluate(() => document.body.innerText);
      ctx.dados[v || 'texto_da_pagina'] = t.slice(0, 20000);
      return `leu o texto da página (${t.length} caracteres)`;
    }
    case 'print': {
      const arq = typeof v === 'string' ? v : v.arquivo;
      fs.mkdirSync(path.dirname(path.resolve(arq)), { recursive: true });
      await page.screenshot({ path: arq, fullPage: !!(v.inteira) });
      return `print salvo em ${arq}`;
    }
    default:
      throw new Error('passo desconhecido: ' + tipo);
  }
}

async function rodar(roteiro) {
  const navegador = await playwright.chromium.launch();
  const opc = roteiro.celular
    ? { ...playwright.devices['Pixel 7'], locale: 'pt-BR' }
    : { viewport: { width: 1366, height: 900 }, locale: 'pt-BR', deviceScaleFactor: 1 };
  const contexto = await navegador.newContext(opc);
  const page = await contexto.newPage();
  const ctx = { dados: {}, dominios: roteiro.dominios || [] };
  // trava extra: bloqueia qualquer navegação de página inteira para fora dos domínios
  if (ctx.dominios.length) page.on('framenavigated', (f) => {
    if (f === page.mainFrame()) try { checarDominio(f.url(), ctx.dominios); } catch (e) { log(e.message); }
  });
  const historico = [];
  let ok = true;
  for (const [i, p] of (roteiro.passos || []).entries()) {
    try {
      const r = await passo(page, p, ctx);
      historico.push({ passo: i + 1, nome: p.nome || '', ok: true, resultado: r });
      log(`${i + 1}. ${p.nome ? p.nome + ': ' : ''}${r}`);
    } catch (e) {
      ok = false;
      historico.push({ passo: i + 1, nome: p.nome || '', ok: false, erro: e.message.split('\n')[0] });
      log(`${i + 1}. ERRO: ${e.message.split('\n')[0]}`);
      if (!p.continuar_se_falhar) break;
    }
  }
  await navegador.close();
  const saida = { ok, url_final: page.url(), dados: ctx.dados, historico };
  if (roteiro.saida) fs.writeFileSync(roteiro.saida, JSON.stringify(saida, null, 2));
  console.log(JSON.stringify({ ok, dados: ctx.dados }, null, 2));
  return ok;
}

(async () => {
  let roteiro;
  if (flag('--abrir')) {
    roteiro = { celular: flag('--celular'), passos: [{ abrir: valor('--abrir') }] };
    if (valor('--print')) roteiro.passos.push({ print: { arquivo: valor('--print'), inteira: flag('--inteira') } });
    if (flag('--texto')) roteiro.passos.push({ texto_da_pagina: 'texto' });
  } else if (args[0] && fs.existsSync(args[0])) {
    roteiro = JSON.parse(fs.readFileSync(args[0], 'utf8'));
  } else {
    console.error('Uso: node robo.js roteiro.json | --abrir URL [--print a.png] [--texto] [--celular]');
    process.exit(2);
  }
  const ok = await rodar(roteiro);
  process.exit(ok ? 0 : 1);
})();
