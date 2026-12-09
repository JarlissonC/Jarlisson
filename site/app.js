(function () {
  var grade = document.getElementById("grade");
  var busca = document.getElementById("busca");
  var ordem = document.getElementById("ordem");
  var contagem = document.getElementById("contagem");
  var catAtual = "todos";
  var icones = { eletroportateis: "🍳", panelas: "🥘", organizacao: "🫙", limpeza: "🧹", casa: "🏠", outros: "🎁" };
  var nomesCat = { eletroportateis: "Eletroportáteis", panelas: "Panelas e utensílios", organizacao: "Organização", limpeza: "Limpeza", casa: "Casa", outros: "Outros achados" };

  function esc(t) {
    return String(t).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function linkValido(l) { return /^https?:\/\//i.test(l || ""); }

  function numero(preco) {
    var m = String(preco || "").match(/[\d.]+,\d{2}|\d+/);
    return m ? parseFloat(m[0].replace(/\./g, "").replace(",", ".")) : NaN;
  }

  function pctOff(p) {
    var a = numero(p.precoAntigo), n = numero(p.preco);
    return a && n && n < a ? Math.round((1 - n / a) * 100) : 0;
  }

  function semAcento(t) {
    return String(t || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }

  // "R$ 1.462,00 no Pix" -> R$ 1.462 com centavos pequenos e observação
  function precoHtml(preco) {
    var s = String(preco || "");
    var m = s.match(/R\$\s*([\d.]+)(?:,(\d{2}))?(.*)$/);
    if (!m) return esc(s);
    return '<span class="moeda">R$</span><span class="inteiro">' + esc(m[1]) + "</span>" +
      (m[2] && m[2] !== "00" ? '<span class="centavos">' + esc(m[2]) + "</span>" : "") +
      (m[3] && m[3].trim() ? '<span class="obs">' + esc(m[3].trim()) + "</span>" : "");
  }

  function estrelas(n) {
    var cheias = Math.round(n), s = "";
    for (var i = 1; i <= 5; i++) s += i <= cheias ? "★" : "☆";
    return s;
  }

  function lista() {
    var q = semAcento(busca.value.trim());
    var o = ordem.value;
    var itens = (window.PRODUTOS || []).map(function (p, i) { return { p: p, i: i }; }).filter(function (x) {
      return !x.p.oculto && (catAtual === "todos" || x.p.categoria === catAtual) &&
        (!q || semAcento(x.p.nome + " " + (nomesCat[x.p.categoria] || "")).indexOf(q) !== -1);
    });
    itens.sort(function (x, y) {
      if (o === "desconto") return pctOff(y.p) - pctOff(x.p) || x.i - y.i;
      if (o === "menor") return numero(x.p.preco) - numero(y.p.preco);
      if (o === "maior") return numero(y.p.preco) - numero(x.p.preco);
      return (y.p.destaque ? 1 : 0) - (x.p.destaque ? 1 : 0) || x.i - y.i;
    });
    return itens.map(function (x) { return x.p; });
  }

  // Guias de compra: card do tipo ganha o botão "Ver guia" (sem mexer em produtos.js)
  var GUIAS = [
    { url: "qual-air-fryer-comprar.html", re: /air ?fryer/i },
    { url: "qual-jogo-de-panelas-comprar.html", re: /jogo de panelas|panela de press[aã]o/i },
    { url: "qual-cafeteira-comprar.html", re: /cafeteira/i },
    { url: "liquidificador-mixer-ou-processador.html", re: /liquidificador|^mixer|processador/i },
    { url: "aspirador-robo-ou-mop.html", re: /aspirador|extratora|\bmop\b/i },
    { url: "como-organizar-a-cozinha.html", re: /potes? de vidro|organizadores de acr|escorredor|estante multiuso/i },
    { url: "utensilios-que-poupam-tempo.html", re: /utens[ií]lios de silicone|fatiador|mandolin|t[áa]bua de corte|afiador/i }
  ];
  // Vídeo oficial da marca por produto (idML -> id do YouTube). Fica aqui, fora do produtos.js,
  // para a rotina das 07:00 não apagar. Produto sem vídeo oficial fica sem a caixinha.
  var VIDEOS = {
    MLB22530387: "vD2-2lRy3Jg", MLB52868715: "NwgpAb-7-kg", MLB45070708: "Ax_PoO0rCXQ",
    MLB18927373: "qEP71mlcnr8", MLB18716121: "EsH1UyuQ4tc", MLB29691832: "dqp1Dxg962A",
    MLB17003267: "RmA5WKjFzjk", MLB24237358: "-ZZWNj1BbcY", MLB22511808: "bxPuN6ARn4U",
    MLB26797982: "ntRuIyikL-o", MLB47285674: "Eudhzudj68Q"
  };
  // Reviews de produto (idML -> página). Fica aqui, fora do produtos.js, para a rotina não apagar.
  var REVIEWS = {
    MLB22530387: "review-air-fryer-mondial-4l.html",
    MLB17003267: "review-dolce-gusto-genio-s-plus.html",
    MLB22511808: "review-aspirador-wap-high-speed-plus.html"
  };
  function videoDe(p) { var v = VIDEOS[p.idML]; return v && /^[\w-]{11}$/.test(v) ? v : null; }
  function guiaDe(p) {
    for (var i = 0; i < GUIAS.length; i++) if (GUIAS[i].re.test(p.nome || "")) return GUIAS[i];
    return null;
  }

  function render() {
    var itens = lista();
    var termo = busca.value.trim();
    contagem.textContent = itens.length + (itens.length === 1 ? " achadinho" : " achadinhos") +
      (catAtual !== "todos" ? " em " + nomesCat[catAtual] : "") +
      (termo ? ' para "' + termo + '"' : "");

    if (!itens.length) {
      grade.innerHTML = '<p class="vazio">Nenhum achadinho encontrado. Tente outra palavra ou categoria.</p>';
      return;
    }

    grade.innerHTML = itens.map(function (p) {
      var img = p.imagem
        ? '<img src="' + esc(p.imagem) + '" alt="' + esc(p.nome) + '" loading="lazy" referrerpolicy="no-referrer">'
        : '<span class="icone" aria-hidden="true">' + (icones[p.categoria] || "🛒") + "</span>";
      var off = pctOff(p);
      var ok = linkValido(p.link);
      var abre = ok ? '<a class="card-link" href="' + esc(p.link) + '" target="_blank" rel="sponsored noopener">' : '<div class="card-link">';
      var fecha = ok ? "</a>" : "</div>";
      var vid = videoDe(p);
      var botao = '<span class="botao' + (ok ? "" : " desativado") + '">' + (ok ? "Ver oferta<span class=\"onde\"> no Mercado Livre</span>" : "Link em breve") + "</span>";
      var notaTxt = p.avaliacao ? String(p.avaliacao).replace(".", ",") : "";
      var nota = p.avaliacao
        ? '<p class="nota"><span class="valor">' + esc(notaTxt) + "</span>" +
          '<span class="estrelas" role="img" aria-label="nota ' + esc(notaTxt) + ' de 5">' + estrelas(p.avaliacao) + "</span>" +
          (p.vendidos ? '<span class="vendidos">' + esc(p.vendidos) + "</span>" : "") + "</p>"
        : (p.vendidos ? '<p class="nota"><span class="vendidos">' + esc(p.vendidos) + "</span></p>" : "");
      return (
        '<article class="card' + (vid ? " com-video" : " sem-video") + '">' + abre +
          '<div class="foto">' + img +
            (p.destaque ? '<span class="selo">Achadinho do dia</span>' : "") +
          "</div>" +
          '<div class="info">' +
            "<h2>" + esc(p.nome) + "</h2>" +
            nota +
            (p.precoAntigo ? '<p class="antigo">' + esc(p.precoAntigo) + "</p>" : "") +
            '<p class="preco">' + precoHtml(p.preco) + (off ? '<span class="off">' + off + "% OFF</span>" : "") + "</p>" +
            (p.porque ? '<p class="porque">' + esc(p.porque) + "</p>" : "") +
            (vid ? "" : botao) +
          "</div>" +
        fecha +
        (vid ? '<div class="card-video" data-video="' + vid + '"><button type="button" class="card-video-play" aria-label="Ver vídeo: ' + esc(p.nome) + '">' +
            '<img src="https://i.ytimg.com/vi/' + vid + '/mqdefault.jpg" alt="" loading="lazy" referrerpolicy="no-referrer">' +
            '<span class="card-video-icone" aria-hidden="true">▶</span><span class="card-video-txt">Vídeo do fabricante</span></button></div>' +
          (ok ? '<a class="card-link card-link-botao" href="' + esc(p.link) + '" target="_blank" rel="sponsored noopener">' + botao + "</a>" : '<div class="card-link-botao">' + botao + "</div>") : "") +
        (REVIEWS[p.idML] ? '<a class="botao-review" href="' + REVIEWS[p.idML] + '" data-produto="' + esc(p.nome) + '">⭐ Ler o review completo</a>' : "") +
        (guiaDe(p) ? '<a class="botao-guia" href="' + guiaDe(p).url + '" data-produto="' + esc(p.nome) + '">📘 Ver guia de compra</a>' : "") +
        "</article>"
      );
    }).join("");
  }

  document.querySelectorAll(".filtro").forEach(function (b) {
    b.addEventListener("click", function () {
      document.querySelectorAll(".filtro").forEach(function (x) { x.classList.remove("ativo"); });
      b.classList.add("ativo");
      catAtual = b.getAttribute("data-cat");
      render();
    });
  });
  busca.addEventListener("input", render);
  ordem.addEventListener("change", render);

  // Registra o clique em "Ver oferta" no Google Ads e no Pixel do Meta (sem dados pessoais)
  function aoClicar(e) {
    var vb = e.target.closest && e.target.closest(".card-video-play");
    if (vb) {
      var box = vb.parentNode, id = box.getAttribute("data-video");
      if (!/^[\w-]{11}$/.test(id)) return;
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0";
      f.title = vb.getAttribute("aria-label");
      f.allow = "autoplay; encrypted-media; picture-in-picture";
      f.allowFullscreen = true;
      box.replaceChild(f, vb);
      if (typeof window.fbq === "function") window.fbq("trackCustom", "AssistiuVideo", { content_name: vb.getAttribute("aria-label").replace("Ver vídeo: ", "") });
      return;
    }
    var g = e.target.closest && e.target.closest("a.botao-guia");
    if (g && typeof window.fbq === "function") {
      window.fbq("trackCustom", "CliqueGuia", { content_name: g.getAttribute("data-produto"), guia: g.getAttribute("href") });
    }
    var rv = e.target.closest && e.target.closest("a.botao-review");
    if (rv && typeof window.fbq === "function") {
      window.fbq("trackCustom", "CliqueReview", { content_name: rv.getAttribute("data-produto"), review: rv.getAttribute("href") });
    }
    var a = e.target.closest && e.target.closest("a.card-link");
    if (!a) return;
    var p = (window.PRODUTOS || []).filter(function (x) { return x.link === a.getAttribute("href"); })[0];
    if (!p) return;
    var v = numero(p.preco);
    // Google Ads: conversão "Clique na oferta" (sem dados pessoais)
    if (typeof window.gtag === "function") {
      window.gtag("event", "conversion", { send_to: "AW-17866222394/q7XVCNnLosgdELrWo8dC", value: 0, currency: "BRL" });
    }
    if (typeof window.fbq !== "function") return;
    var dados = { content_name: p.nome, content_category: nomesCat[p.categoria] || p.categoria, content_type: "product" };
    if (v) { dados.value = v; dados.currency = "BRL"; }
    var vt = a.closest(".vitrine");
    if (vt) dados.vitrine = vt.getAttribute("data-vitrine");
    if (temaAtivo) dados.tema = temaAtivo.id;
    window.fbq("track", "ViewContent", dados);
    window.fbq("trackCustom", "CliqueOferta", dados);
  }
  grade.addEventListener("click", aoClicar);

  document.getElementById("ano").textContent = new Date().getFullYear();
  var atu = document.getElementById("atualizado");
  if (atu && window.ATUALIZADO_EM) atu.textContent = "Preços conferidos em " + window.ATUALIZADO_EM + ".";

  // ---------- Cadastro de ofertas por e-mail ----------
  var form = document.getElementById("form-cadastro");
  if (form) {
    var abertoEm = Date.now();
    var msg = document.getElementById("cadastro-msg");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var dados = new FormData(form);
      var email = String(dados.get("email") || "").trim();
      msg.className = "cadastro-msg";
      if (!String(dados.get("nome") || "").trim()) { msg.textContent = "Informe seu nome."; msg.classList.add("erro"); return; }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { msg.textContent = "Informe um e-mail válido."; msg.classList.add("erro"); return; }
      if (!dados.get("consentimento")) { msg.textContent = "Marque a caixa de autorização para receber as ofertas."; msg.classList.add("erro"); return; }
      dados.append("t", String(abertoEm));
      dados.append("origem", "site");
      var botao = form.querySelector("button");
      botao.disabled = true; botao.textContent = "Enviando...";
      fetch("cadastro.php", { method: "POST", body: dados })
        .then(function (r) { return r.json(); })
        .then(function (r) {
          msg.textContent = r.mensagem || (r.ok ? "Cadastro recebido!" : "Não foi possível cadastrar.");
          msg.classList.add(r.ok ? "ok" : "erro");
          if (r.ok) form.reset();
        })
        .catch(function () {
          msg.textContent = "Não foi possível enviar agora. Tente de novo em instantes.";
          msg.classList.add("erro");
        })
        .then(function () { botao.disabled = false; botao.textContent = "Quero receber as ofertas"; });
    });
  }

  // ---------- Tema por data (temas.js) ----------
  // temas.js é carregado por aqui mesmo, então o index.html não precisa mudar
  // e a rotina das 07:00 (que só mexe em produtos.js) não interfere.
  var temaAtivo = null;
  function hojeBrasilia() { return new Date(Date.now() - 3 * 3600e3).toISOString().slice(0, 10); }
  function escolherTema(temas) {
    var pedido = (location.search.match(/[?&]tema=([\w-]+)/) || [])[1];
    if (pedido === "nenhum") return null;
    if (pedido) return temas.filter(function (t) { return t.id === pedido; })[0] || null;
    var hoje = hojeBrasilia();
    return temas.filter(function (t) { return t.aprovado && t.inicio <= hoje && hoje <= t.fim; })[0] || null;
  }
  function produtosDaVitrine(v, usados) {
    var re = v.nome ? new RegExp(v.nome, "i") : null;
    var fora = v.fora ? new RegExp(v.fora, "i") : null;
    return (window.PRODUTOS || []).filter(function (p) {
      var n = numero(p.preco);
      return !p.oculto && linkValido(p.link) && !usados[p.link] &&
        (!re || re.test(p.nome || "")) && (!fora || !fora.test(p.nome || "")) &&
        (!v.categorias || v.categorias.indexOf(p.categoria) !== -1) &&
        (!v.precoMax || (n && n <= v.precoMax)) &&
        (!v.precoMin || (n && n >= v.precoMin));
    }).sort(function (x, y) {
      return (y.avaliacao || 0) - (x.avaliacao || 0) || pctOff(y) - pctOff(x);
    }).slice(0, v.limite || 8).map(function (p) { usados[p.link] = 1; return p; });
  }
  function aplicarTema(t) {
    temaAtivo = t;
    var raiz = document.documentElement.style, c = t.cores || {};
    if (c.marca) raiz.setProperty("--marca", c.marca);
    if (c.marcaEscura) raiz.setProperty("--marca-escura", c.marcaEscura);
    if (c.marcaClara) raiz.setProperty("--marca-clara", c.marcaClara);
    if (c.acento) raiz.setProperty("--acento", c.acento);
    document.body.setAttribute("data-tema", t.id);
    var cor = document.querySelector('meta[name="theme-color"]');
    if (cor && c.marca) cor.setAttribute("content", c.marca);

    var b = t.banner || {};
    var sec = document.createElement("section");
    sec.className = "tema";
    sec.setAttribute("aria-label", t.nome);
    var usados = {}; // o mesmo produto não se repete em duas vitrines
    var vitrinesHtml = (t.vitrines || []).map(function (v, i) {
      var itens = produtosDaVitrine(v, usados);
      if (itens.length < 2) return "";
      return '<div class="vitrine" data-vitrine="' + esc(t.id + "-" + (i + 1)) + '">' +
        "<h2>" + esc(v.titulo) + "</h2>" + (v.descricao ? '<p class="vitrine-desc">' + esc(v.descricao) + "</p>" : "") +
        '<div class="vitrine-faixa">' + itens.map(function (p) {
          var off = pctOff(p);
          return '<a class="card-link vitrine-item" href="' + esc(p.link) + '" target="_blank" rel="sponsored noopener">' +
            '<span class="vitrine-foto">' + (p.imagem ? '<img src="' + esc(p.imagem) + '" alt="' + esc(p.nome) + '" loading="lazy" referrerpolicy="no-referrer">' : "") + "</span>" +
            '<span class="vitrine-nome">' + esc(p.nome) + "</span>" +
            '<span class="vitrine-preco">' + precoHtml(p.preco) + (off ? '<span class="off">' + off + "% OFF</span>" : "") + "</span>" +
            '<span class="vitrine-botao">Ver oferta</span></a>';
        }).join("") + "</div></div>";
    }).join("");
    sec.innerHTML =
      '<div class="container">' +
        '<div class="tema-banner">' +
          '<div class="tema-texto">' +
            (b.etiqueta ? '<span class="tema-etiqueta">' + esc(b.etiqueta) + "</span>" : "") +
            "<h2>" + esc(b.titulo || t.nome) + "</h2>" +
            (b.texto ? "<p>" + esc(b.texto) + "</p>" : "") +
            (b.nota ? '<p class="tema-nota">' + esc(b.nota) + "</p>" : "") +
          "</div>" +
          (b.imagem ? '<img class="tema-img" src="' + esc(b.imagem) + '" alt="' + esc(b.alt || "") + '">' : "") +
        "</div>" + vitrinesHtml +
      "</div>";
    var hero = document.querySelector(".hero");
    if (hero && hero.parentNode) hero.parentNode.insertBefore(sec, hero.nextSibling);
    sec.addEventListener("click", aoClicar);
    if (typeof window.fbq === "function") window.fbq("trackCustom", "VerTema", { tema: t.id });
  }
  function iniciarTema() {
    try { var t = escolherTema(window.TEMAS || []); if (t) aplicarTema(t); } catch (err) { /* tema nunca derruba a página */ }
  }
  if (window.TEMAS) iniciarTema();
  else {
    var st = document.createElement("script");
    st.src = "temas.js?v=" + hojeBrasilia().replace(/-/g, "");
    st.onload = iniciarTema;
    document.body.appendChild(st);
  }

  render();
})();
