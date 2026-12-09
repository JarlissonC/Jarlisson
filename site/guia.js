// Guias de compra: completa cada caixa de produto com o preço e a nota de hoje,
// lidos de produtos.js (que a rotina das 07:00 atualiza). O texto do guia não
// traz preço fixo; se o produto sumir ou ficar oculto, a caixa avisa.
(function () {
  var lista = window.PRODUTOS || [];
  function acha(id) {
    for (var i = 0; i < lista.length; i++) if (lista[i].idML === id) return lista[i];
    return null;
  }
  function esc(t) {
    return String(t).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function numero(preco) {
    var m = String(preco || "").match(/[\d.]+,\d{2}|\d+/);
    return m ? parseFloat(m[0].replace(/\./g, "").replace(",", ".")) : NaN;
  }
  var data = window.ATUALIZADO_EM ? " em " + esc(window.ATUALIZADO_EM) : "";

  document.querySelectorAll("[data-produto]").forEach(function (caixa) {
    var p = acha(caixa.getAttribute("data-produto"));
    var precoEl = caixa.querySelector(".guia-preco");
    var link = caixa.querySelector("a.guia-botao");
    if (!p || p.oculto) {
      if (precoEl) precoEl.textContent = "Oferta indisponível no momento. Veja outros achados na página inicial.";
      if (link) { link.removeAttribute("href"); link.classList.add("desativado"); link.textContent = "Indisponível"; }
      return;
    }
    if (link && /^https?:\/\//i.test(p.link || "")) link.setAttribute("href", p.link);
    if (precoEl) {
      var nota = p.avaliacao ? " · nota " + esc(String(p.avaliacao).replace(".", ",")) + " no Mercado Livre" : "";
      precoEl.innerHTML = "Preço conferido" + data + ": <strong>" + esc(p.preco) + "</strong>" + nota +
        ". <span>O preço muda; confira na oferta.</span>";
    }
  });

  // Mede o clique em "Ver oferta" igual à página inicial (sem dados pessoais)
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a.guia-botao[href]");
    if (!a) return;
    var caixa = a.closest("[data-produto]");
    var p = caixa && acha(caixa.getAttribute("data-produto"));
    if (!p) return;
    if (typeof window.gtag === "function") {
      window.gtag("event", "conversion", { send_to: "AW-17866222394/q7XVCNnLosgdELrWo8dC", value: 0, currency: "BRL" });
    }
    if (typeof window.fbq !== "function") return;
    var dados = { content_name: p.nome, content_category: "Guia: " + document.body.getAttribute("data-guia"), content_type: "product" };
    var v = numero(p.preco);
    if (v) { dados.value = v; dados.currency = "BRL"; }
    window.fbq("track", "ViewContent", dados);
    window.fbq("trackCustom", "CliqueOferta", dados);
  });

  // Vídeo do YouTube: só carrega o player (youtube-nocookie) quando a pessoa clica
  document.querySelectorAll(".video-yt").forEach(function (box) {
    var botao = box.querySelector(".video-play");
    if (!botao) return;
    botao.addEventListener("click", function () {
      var id = box.getAttribute("data-video");
      if (!/^[\w-]{11}$/.test(id)) return;
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0";
      f.title = botao.getAttribute("aria-label") || "Vídeo";
      f.allow = "autoplay; encrypted-media; picture-in-picture";
      f.allowFullscreen = true;
      f.loading = "lazy";
      box.replaceChild(f, botao);
    });
  });

  var ano = document.getElementById("ano");
  if (ano) ano.textContent = new Date().getFullYear();
})();
