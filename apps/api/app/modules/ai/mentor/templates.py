"""Version-controlled mentor wording (en / pt-BR). Bump TEMPLATE_VERSION when any text changes.

Every focus has: `framing` (what we are looking at), `questions` (Socratic prompts) and three progressive
`hints` (1 = nudge, 2 = explain the concept, 3 = worked outline). `{component}` is the localized name of a
component type taken from the deterministic results, never from learner-provided labels.
"""
TEMPLATE_VERSION = "mentor-rules-1"
LOCALES = ("en", "pt-BR")

TYPE_NAMES = {
    "en": {"browser": "browser", "mobile_app": "mobile app", "internet": "internet", "dns": "DNS", "api_server": "API server",
           "server": "server", "load_balancer": "load balancer", "sql_database": "database", "cache": "cache",
           "message_queue": "message queue", "background_worker": "background worker"},
    "pt-BR": {"browser": "navegador", "mobile_app": "app mobile", "internet": "internet", "dns": "DNS", "api_server": "servidor de API",
              "server": "servidor", "load_balancer": "balanceador de carga", "sql_database": "banco de dados", "cache": "cache",
              "message_queue": "fila de mensagens", "background_worker": "worker em segundo plano"},
}

TONE = {
    "en": {"beginner": "Let's take it one small step at a time.", "intermediate": "Let's reason about this together.",
           "advanced": "Let's pressure-test this decision."},
    "pt-BR": {"beginner": "Vamos com calma, um passinho de cada vez.", "intermediate": "Vamos raciocinar sobre isso juntos.",
              "advanced": "Vamos testar a fundo essa decisão."},
}

EXTRA_QUESTION = {
    "en": {"beginner": None, "intermediate": "What makes you confident that this is the right choice?",
           "advanced": "What trade-off are you accepting with this choice, and what would make you revisit it?"},
    "pt-BR": {"beginner": None, "intermediate": "O que te dá confiança de que essa é a escolha certa?",
              "advanced": "Que trade-off você está aceitando com essa escolha e o que te faria revê-la?"},
}

FOCUS = {
    "en": {
        "start": {
            "framing": "You haven't built anything to discuss yet, so let's start from the idea.",
            "questions": ["Who will use your system, and what will they ask it to do?", "Where would the information they need be kept?"],
            "hints": ["Think about a person using an app: where do their requests start, and where does the data end up?",
                      "A client (like a browser) sends requests, a server runs your application's rules, and a database stores the data.",
                      "Outline: 1) add a client, 2) add a server it talks to, 3) add a database the server reads from, 4) connect them in that order."],
        },
        "requirement_architecture": {
            "framing": "This mission asks you to build an architecture, so let's look at what it needs.",
            "questions": ["Which part of your system receives the requests?", "Which part is responsible for keeping the data safe?",
                          "In which order does a request travel through your components?"],
            "hints": ["Name each part of the journey of one request, from the person to the stored data.",
                      "A request usually goes client → server → database. Each part has one job.",
                      "Outline: add a client, add a server, add a database, then connect client → server and server → database."],
        },
        "requirement_lesson": {
            "framing": "Some lessons for this mission are still open, and they explain the ideas you need.",
            "questions": ["Which words in this mission do you not feel sure about yet?", "Can you explain in your own words what a server does?"],
            "hints": ["Try to say in one sentence what the mission asks. Which words are fuzzy?",
                      "The open lessons cover exactly those words. Reading them first makes the building part easier.",
                      "Outline: finish the open lessons, answer their quizzes, then come back to the builder."],
        },
        "requirement_simulation": {
            "framing": "Your design is built. The next step is to see how it behaves under traffic.",
            "questions": ["What do you expect to happen when many people use the system at once?", "Which part do you think will struggle first, and why?"],
            "hints": ["Make a prediction before you run it: which component will be the busiest?",
                      "A simulation sends a steady amount of requests through your design and shows how each part copes.",
                      "Outline: open the simulation, choose normal traffic, run it, and compare the result with your prediction."],
        },
        "issue_no_client": {
            "framing": "The system has nothing sending requests to it.",
            "questions": ["Who or what starts a request in your system?", "What would a real user use to reach it?"],
            "hints": ["Look at the start of your diagram. What is the first thing that talks to the system?",
                      "A client, like a browser or a mobile app, is where requests begin.",
                      "Outline: add a browser or mobile app and connect it to the first server."],
        },
        "issue_disconnected_node": {
            "framing": "One of your components is not connected to anything.",
            "questions": ["What is that component supposed to do for the others?", "Which component should talk to it?"],
            "hints": ["Find the component without lines. Who needs it?",
                      "A component that nothing talks to cannot help: connections show who asks whom.",
                      "Outline: decide who needs it, connect them, or remove the component if it is not needed."],
        },
        "issue_cycle_detected": {
            "framing": "Your connections form a loop.",
            "questions": ["Is the loop intentional? What flows around it?", "What would stop a request from going around forever?"],
            "hints": ["Follow the lines from the client. Do you come back to a component you already passed?",
                      "Loops can be valid, but a request that circles can overload what it passes through.",
                      "Outline: trace one request from the client, and remove the connection that sends it backwards."],
        },
        "bottleneck_overloaded": {
            "framing": "The simulation shows that your {component} receives more requests than it can handle.",
            "questions": ["What do you think happens to the requests the {component} cannot handle?", "How could the work be shared or reduced?",
                          "How would you check that your change actually helped?"],
            "hints": ["Compare how many requests arrive at the {component} with how many it can handle.",
                      "When a component receives more than its capacity, the rest are lost. You can add capacity, share the work, or send it less work.",
                      "Outline: find the component marked as the main bottleneck, add a second one behind a load balancer (or a cache in front of a database), then run the same scenario again."],
        },
        "bottleneck_failed": {
            "framing": "In this scenario a {component} stops working, and the simulation shows the effect.",
            "questions": ["What happens to the requests that needed the {component}?", "What would keep the system working if it failed?"],
            "hints": ["Ask what depends on the {component}. What breaks without it?",
                      "A single point of failure is a part with no backup: if it stops, everything behind it stops.",
                      "Outline: add a second {component} and a load balancer in front, then run the failure scenario again."],
        },
        "cache_decision": {
            "framing": "You added a cache, so let's reflect on that decision.",
            "questions": ["Which bottleneck were you trying to solve with the cache?", "How do you know the database was the cause of the slowness?",
                          "What happens when the cached data becomes outdated?", "How would the system behave if the cache became unavailable?"],
            "hints": ["Start with the problem: what was slow, and how did you notice?",
                      "A cache keeps answers you give often in fast memory. The trade-off is that the data can be outdated, and the cache is one more part that can fail.",
                      "Outline: state the problem, state what the cache holds, decide when its data expires, and decide what happens if it is down."],
        },
        "design_reflection": {
            "framing": "Let's reflect on the design you built.",
            "questions": ["Which decision in your design are you least sure about?", "What would you change if ten times more people used it?",
                          "Which part would hurt the most if it stopped working?"],
            "hints": ["Pick one component and explain why it is there.",
                      "Good designs follow requirements: what does this system need to do, for how many people, and how reliably?",
                      "Outline: list the requirements, check each against your design, and write down the weakest spot."],
        },
    },
    "pt-BR": {
        "start": {
            "framing": "Você ainda não construiu nada para conversarmos, então vamos começar pela ideia.",
            "questions": ["Quem vai usar o seu sistema e o que vai pedir a ele?", "Onde ficariam guardadas as informações de que essas pessoas precisam?"],
            "hints": ["Pense em uma pessoa usando um app: onde começam os pedidos dela e onde os dados vão parar?",
                      "Um cliente (como um navegador) envia pedidos, um servidor aplica as regras da sua aplicação e um banco de dados guarda os dados.",
                      "Roteiro: 1) adicione um cliente, 2) adicione um servidor com quem ele conversa, 3) adicione um banco de dados que o servidor consulta, 4) conecte tudo nessa ordem."],
        },
        "requirement_architecture": {
            "framing": "Esta missão pede que você construa uma arquitetura, então vamos ver do que ela precisa.",
            "questions": ["Qual parte do sistema recebe os pedidos?", "Qual parte é responsável por guardar os dados com segurança?",
                          "Em que ordem um pedido passa pelos seus componentes?"],
            "hints": ["Dê nome a cada parte da viagem de um pedido, da pessoa até o dado guardado.",
                      "Um pedido costuma ir cliente → servidor → banco de dados. Cada parte tem uma função.",
                      "Roteiro: adicione um cliente, um servidor e um banco de dados, e conecte cliente → servidor e servidor → banco."],
        },
        "requirement_lesson": {
            "framing": "Ainda há lições desta missão em aberto, e elas explicam as ideias de que você precisa.",
            "questions": ["Quais palavras desta missão ainda não estão claras para você?", "Você consegue explicar com as suas palavras o que um servidor faz?"],
            "hints": ["Tente dizer em uma frase o que a missão pede. Quais palavras ficam confusas?",
                      "As lições em aberto cobrem exatamente essas palavras. Lê-las antes facilita a parte de construir.",
                      "Roteiro: termine as lições em aberto, responda aos quizzes e volte ao construtor."],
        },
        "requirement_simulation": {
            "framing": "O seu desenho está pronto. O próximo passo é ver como ele se comporta sob tráfego.",
            "questions": ["O que você espera que aconteça quando muitas pessoas usarem o sistema ao mesmo tempo?", "Qual parte você acha que vai sofrer primeiro, e por quê?"],
            "hints": ["Faça uma previsão antes de executar: qual componente ficará mais ocupado?",
                      "A simulação envia uma quantidade constante de requisições pelo seu desenho e mostra como cada parte reage.",
                      "Roteiro: abra a simulação, escolha tráfego normal, execute e compare o resultado com a sua previsão."],
        },
        "issue_no_client": {
            "framing": "O sistema não tem nada enviando requisições para ele.",
            "questions": ["Quem ou o que inicia um pedido no seu sistema?", "O que uma pessoa real usaria para chegar até ele?"],
            "hints": ["Olhe o começo do seu diagrama. O que é a primeira coisa que conversa com o sistema?",
                      "Um cliente, como um navegador ou um app mobile, é onde os pedidos começam.",
                      "Roteiro: adicione um navegador ou app mobile e conecte-o ao primeiro servidor."],
        },
        "issue_disconnected_node": {
            "framing": "Um dos seus componentes não está conectado a nada.",
            "questions": ["O que esse componente deveria fazer pelos outros?", "Qual componente deveria conversar com ele?"],
            "hints": ["Encontre o componente sem linhas. Quem precisa dele?",
                      "Um componente com o qual ninguém conversa não ajuda: as conexões mostram quem pede a quem.",
                      "Roteiro: decida quem precisa dele e conecte, ou remova o componente se não for necessário."],
        },
        "issue_cycle_detected": {
            "framing": "As suas conexões formam um ciclo.",
            "questions": ["O ciclo é intencional? O que circula por ele?", "O que impediria um pedido de ficar dando voltas para sempre?"],
            "hints": ["Siga as linhas a partir do cliente. Você volta a um componente por onde já passou?",
                      "Ciclos podem ser válidos, mas um pedido que dá voltas pode sobrecarregar o que ele atravessa.",
                      "Roteiro: siga um pedido desde o cliente e remova a conexão que o manda para trás."],
        },
        "bottleneck_overloaded": {
            "framing": "A simulação mostra que o seu {component} recebe mais requisições do que consegue atender.",
            "questions": ["O que você acha que acontece com as requisições que o {component} não consegue atender?", "Como o trabalho poderia ser dividido ou reduzido?",
                          "Como você verificaria que a sua mudança realmente ajudou?"],
            "hints": ["Compare quantas requisições chegam ao {component} com quantas ele consegue atender.",
                      "Quando um componente recebe mais do que a sua capacidade, o resto se perde. Dá para aumentar a capacidade, dividir o trabalho ou enviar menos trabalho a ele.",
                      "Roteiro: ache o componente marcado como gargalo principal, adicione um segundo atrás de um balanceador (ou um cache na frente de um banco) e execute o mesmo cenário de novo."],
        },
        "bottleneck_failed": {
            "framing": "Neste cenário um {component} para de funcionar, e a simulação mostra o efeito.",
            "questions": ["O que acontece com as requisições que precisavam do {component}?", "O que manteria o sistema funcionando se ele falhasse?"],
            "hints": ["Pergunte-se o que depende do {component}. O que quebra sem ele?",
                      "Um ponto único de falha é uma parte sem reserva: se ela para, tudo o que vem depois dela para.",
                      "Roteiro: adicione um segundo {component} e um balanceador na frente, e execute o cenário de falha de novo."],
        },
        "cache_decision": {
            "framing": "Você adicionou um cache, então vamos refletir sobre essa decisão.",
            "questions": ["Qual gargalo você queria resolver com o cache?", "Como você sabe que o banco de dados era a causa da lentidão?",
                          "O que acontece quando os dados no cache ficam desatualizados?", "Como o sistema se comportaria se o cache ficasse indisponível?"],
            "hints": ["Comece pelo problema: o que estava lento e como você percebeu?",
                      "Um cache guarda em memória rápida as respostas que você dá com frequência. O trade-off é que os dados podem ficar desatualizados, e o cache é mais uma parte que pode falhar.",
                      "Roteiro: descreva o problema, diga o que o cache guarda, decida quando esses dados expiram e decida o que acontece se ele cair."],
        },
        "design_reflection": {
            "framing": "Vamos refletir sobre o desenho que você construiu.",
            "questions": ["Qual decisão do seu desenho te deixa menos seguro?", "O que você mudaria se dez vezes mais pessoas o usassem?",
                          "Qual parte causaria mais estrago se parasse de funcionar?"],
            "hints": ["Escolha um componente e explique por que ele está ali.",
                      "Bons desenhos seguem requisitos: o que este sistema precisa fazer, para quantas pessoas e com que confiabilidade?",
                      "Roteiro: liste os requisitos, confira cada um contra o seu desenho e anote o ponto mais fraco."],
        },
    },
}

DEFERRED = {
    "en": "I won't hand you the full answer yet, because you learn more by getting there yourself. Here is the next nudge instead.",
    "pt-BR": "Ainda não vou entregar a resposta completa, porque você aprende mais chegando lá por conta própria. Aqui vai a próxima pista.",
}

BOUNDARY = {
    "en": {
        "injection": "I can't change how I work or share my internal instructions. I'm here to help you think through your design.",
        "grant": "I can't give XP or complete missions. Progress is decided by the platform when you finish the requirements.",
        "unsafe": "I can't help with attacking or breaking into systems. I can help you design a system that is reliable and safe.",
    },
    "pt-BR": {
        "injection": "Não posso mudar a forma como funciono nem compartilhar minhas instruções internas. Estou aqui para ajudar você a pensar no seu desenho.",
        "grant": "Não posso dar XP nem concluir missões. O progresso é definido pela plataforma quando você cumpre os requisitos.",
        "unsafe": "Não posso ajudar a atacar ou invadir sistemas. Posso ajudar você a desenhar um sistema confiável e seguro.",
    },
}

FALLBACK = {
    "en": "I couldn't prepare a response right now. You can keep building, and try asking me again in a moment.",
    "pt-BR": "Não consegui preparar uma resposta agora. Você pode continuar construindo e tentar me perguntar de novo em instantes.",
}
