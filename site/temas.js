// ============================================================
//  TEMAS POR DATA (Natal, Dia das Mães, Black Friday...)
// ------------------------------------------------------------
//  A rotina das 07:00 NÃO mexe neste arquivo: ela só atualiza produtos.js.
//  As vitrines escolhem os produtos por regra (nome, categoria, preço),
//  então sempre usam o preço do dia e pulam o que estiver oculto.
//
//  inicio / fim: datas no horário de Brasília (AAAA-MM-DD), fim incluso.
//  aprovado:     só entra no ar sozinho quando for true (o dono aprovou).
//                Para ver antes: qidinamico.com.br/?tema=natal
//  cores:        trocam as cores do site enquanto o tema vale (nunca amarelo do ML).
//  vitrines:     faixas de produtos acima da grade. Regras:
//                  nome: trecho de regex (sem acento faz diferença: use [aã])
//                  categorias: lista de categorias aceitas
//                  fora: regex de nomes para deixar de fora
//                  precoMax / precoMin: em reais
//                Um produto que já apareceu numa vitrine não se repete nas seguintes.
//                  limite: quantos produtos no máximo
//  Regras de texto: sem urgência falsa, sem "menor preço", sem frete grátis,
//  sem preço fixo. O aviso de afiliado continua no rodapé da página.
// ============================================================
window.TEMAS = [
  {
    id: "natal",
    nome: "Natal",
    inicio: "2026-12-01",
    fim: "2026-12-25",
    aprovado: true, // aprovado pelo dono em 09/12/2026
    cores: { marca: "#1e5b3a", marcaEscura: "#123d27", marcaClara: "#fbeeea", acento: "#c8102e" },
    banner: {
      etiqueta: "🎄 Especial de Natal",
      titulo: "Natal com cara de casa",
      texto: "Presentes úteis para quem cozinha, organiza e recebe a família. Separamos por tipo e por faixa de preço, só com produtos de nota alta.",
      nota: "Vai dar de presente? Confira o prazo de entrega na página do produto antes de comprar.",
      imagem: "img/temas/natal.svg",
      alt: "Robô do Achadinhos com gorro de Natal segurando um presente"
    },
    vitrines: [
      {
        titulo: "🎁 Para quem ama cozinhar",
        descricao: "Aparelhos que mudam a rotina da cozinha.",
        nome: "air ?fryer|cafeteira|multiprocessador|liquidificador|jogo de panelas|panela de press[aã]o|mixer turbo",
        limite: 8
      },
      {
        titulo: "💚 Presentes até R$ 50",
        descricao: "Lembrancinhas úteis para amigo secreto e família.",
        categorias: ["panelas", "organizacao", "casa", "eletroportateis"],
        precoMax: 50,
        fora: "arejador|cortina|tapete",
        limite: 8
      },
      {
        titulo: "🍽️ Para a ceia e as festas",
        descricao: "Preparar, servir e guardar as sobras.",
        nome: "forma|jarra|potes? de vidro|t[áa]bua|utens[ií]lios de silicone|porta azeite|caixa t[ée]rmica|copo t[ée]rmico",
        limite: 8
      }
    ]
  },
  {
    id: "ano-novo-verao",
    nome: "Ano novo e verão",
    inicio: "2026-12-26",
    fim: "2027-01-10",
    aprovado: false,
    cores: { marca: "#0b5d6e", marcaEscura: "#084552", marcaClara: "#e4f3f6", acento: "#ff6b3d" },
    banner: {
      etiqueta: "✨ Ano novo",
      titulo: "Casa organizada e fresquinha para 2027",
      texto: "Organização, limpeza e o que ajuda a enfrentar o calor do verão.",
      imagem: "",
      alt: ""
    },
    vitrines: [
      { titulo: "🫙 Comece o ano organizado", categorias: ["organizacao"], limite: 8 },
      { titulo: "☀️ Para o calor", nome: "ventilador|copo t[ée]rmico|caixa t[ée]rmica|jarra", limite: 8 },
      { titulo: "🧹 Faxina de começo de ano", categorias: ["limpeza"], limite: 8 }
    ]
  },
  {
    id: "volta-as-aulas",
    nome: "Volta às aulas",
    inicio: "2027-01-11",
    fim: "2027-02-28",
    aprovado: false,
    cores: { marca: "#24508f", marcaEscura: "#1a3b6b", marcaClara: "#e8eef8", acento: "#ff6b3d" },
    banner: {
      etiqueta: "🎒 Volta às aulas",
      titulo: "Lancheira e marmita sem complicação",
      texto: "Potes, copos térmicos e aparelhos que adiantam a comida da semana.",
      imagem: "",
      alt: ""
    },
    vitrines: [
      { titulo: "🍱 Marmita e lanche", nome: "potes? de vidro|copo t[ée]rmico|jarra", limite: 8 },
      { titulo: "⏱️ Comida da semana mais rápida", nome: "air ?fryer|panela de press[aã]o|processador|cozedor de ovos", limite: 8 }
    ]
  }
];
