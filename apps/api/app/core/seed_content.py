"""Seed lesson content for the first vertical slice (Mission 02 — Build Your First App).

Content follows the versioned LessonContent contract (schema_version 1, plain text only).
Quiz answers are option indexes, so they are language independent.
"""

LESSONS = [
    {
        "module": "applications",
        "slug": "client-server-database",
        "order": 1,
        "content": {
            "en": {
                "title": "Client, Server and Database",
                "objectives": [
                    "Explain what a client, a server and a database are",
                    "Describe how the three work together when you use an app",
                ],
                "blocks": [
                    {"type": "heading", "text": "Three roles in every app"},
                    {"type": "paragraph", "text": "When you open an app on your phone, three different things cooperate to show you what you asked for."},
                    {"type": "glossary", "term": "Client", "definition": "The program the user interacts with, like a browser or a phone app. It asks for things."},
                    {"type": "glossary", "term": "Server", "definition": "A computer program that is always on, waiting for requests. It decides what to answer."},
                    {"type": "glossary", "term": "Database", "definition": "Organized storage where the app keeps its information, like users and messages, so it is not lost."},
                    {"type": "callout", "variant": "analogy", "text": "Think of a restaurant: the client is the customer, the server is the waiter who takes the order and brings the food, and the database is the pantry where ingredients are stored. It is only an analogy: real servers are programs, not people."},
                    {"type": "heading", "text": "What happens when you open your inbox"},
                    {"type": "list", "items": ["The client (your browser) asks the server for your emails.", "The server checks who you are and asks the database for your messages.", "The database returns the messages and the server sends them to your client.", "The client shows them on your screen."]},
                ],
                "quiz": {
                    "title": "Check your understanding",
                    "questions": [
                        {"text": "Which part of an app is the program the user directly interacts with?", "options": ["Client", "Server", "Database"], "answer": 0, "explanation": "The client is what the user sees and uses, such as a browser or a phone app."},
                        {"text": "Where does an app permanently keep information such as users and messages?", "options": ["In the client", "In the database", "In the network cable"], "answer": 1, "explanation": "The database is the organized storage that keeps data safe even when the app is closed."},
                        {"text": "A client usually talks to the database directly, without a server in between.", "options": ["True", "False"], "type": "true_false", "answer": 1, "explanation": "Usually the client asks the server, and the server talks to the database. This lets the server check who is asking and what they may see."},
                    ],
                },
            },
            "pt-BR": {
                "title": "Cliente, Servidor e Banco de Dados",
                "objectives": [
                    "Explicar o que são cliente, servidor e banco de dados",
                    "Descrever como os três trabalham juntos quando você usa um app",
                ],
                "blocks": [
                    {"type": "heading", "text": "Três papéis em todo app"},
                    {"type": "paragraph", "text": "Quando você abre um app no celular, três coisas diferentes cooperam para mostrar o que você pediu."},
                    {"type": "glossary", "term": "Cliente (client)", "definition": "O programa com o qual o usuário interage, como um navegador ou um app de celular. Ele faz os pedidos."},
                    {"type": "glossary", "term": "Servidor (server)", "definition": "Um programa que fica sempre ligado, esperando pedidos. Ele decide o que responder."},
                    {"type": "glossary", "term": "Banco de dados (database)", "definition": "Armazenamento organizado onde o app guarda suas informações, como usuários e mensagens, para que não se percam."},
                    {"type": "callout", "variant": "analogy", "text": "Pense em um restaurante: o cliente é o freguês, o servidor é o garçom que anota o pedido e traz a comida, e o banco de dados é a despensa onde os ingredientes ficam guardados. É só uma analogia: servidores reais são programas, não pessoas."},
                    {"type": "heading", "text": "O que acontece quando você abre sua caixa de e-mails"},
                    {"type": "list", "items": ["O cliente (seu navegador) pede seus e-mails ao servidor.", "O servidor confere quem é você e pede suas mensagens ao banco de dados.", "O banco de dados devolve as mensagens e o servidor as envia ao seu cliente.", "O cliente as mostra na sua tela."]},
                ],
                "quiz": {
                    "title": "Verifique o que você entendeu",
                    "questions": [
                        {"text": "Qual parte de um app é o programa com o qual o usuário interage diretamente?", "options": ["Cliente", "Servidor", "Banco de dados"], "answer": 0, "explanation": "O cliente é o que o usuário vê e usa, como um navegador ou um app de celular."},
                        {"text": "Onde um app guarda de forma permanente informações como usuários e mensagens?", "options": ["No cliente", "No banco de dados", "No cabo de rede"], "answer": 1, "explanation": "O banco de dados é o armazenamento organizado que mantém os dados seguros mesmo com o app fechado."},
                        {"text": "Normalmente o cliente fala direto com o banco de dados, sem servidor no meio.", "options": ["Verdadeiro", "Falso"], "type": "true_false", "answer": 1, "explanation": "Normalmente o cliente pede ao servidor, e o servidor fala com o banco de dados. Assim o servidor confere quem está pedindo e o que essa pessoa pode ver."},
                    ],
                },
            },
        },
    },
    {
        "module": "web",
        "slug": "how-http-works",
        "order": 1,
        "content": {
            "en": {
                "title": "How a web request works (HTTP)",
                "objectives": ["Explain what an HTTP request and response are", "Recognize what a status code tells you"],
                "blocks": [
                    {"type": "heading", "text": "A conversation in two steps"},
                    {"type": "paragraph", "text": "Every time a page loads, the client sends a request and the server sends back a response."},
                    {"type": "glossary", "term": "HTTP", "definition": "The set of rules clients and servers use to talk to each other on the web."},
                    {"type": "glossary", "term": "Status code", "definition": "A number in the response that summarizes the result. 200 means success, 404 means not found."},
                    {"type": "callout", "variant": "example", "text": "Typing a web address and pressing Enter sends a GET request: 'please give me this page'. The server answers with the page and the status code 200."},
                ],
                "quiz": {
                    "title": "Check your understanding",
                    "questions": [
                        {"text": "What does a server send back after receiving a request?", "options": ["A response", "Another request", "A database"], "answer": 0, "explanation": "A request is always answered with a response."},
                        {"text": "What does the status code 404 mean?", "options": ["Success", "The server is too fast", "The page was not found"], "answer": 2, "explanation": "404 means the server could not find what was requested."},
                        {"text": "HTTP is the set of rules clients and servers use to communicate on the web.", "options": ["True", "False"], "type": "true_false", "answer": 0, "explanation": "That is exactly what HTTP is: a shared language for requests and responses."},
                    ],
                },
            },
            "pt-BR": {
                "title": "Como funciona uma requisição web (HTTP)",
                "objectives": ["Explicar o que são requisição e resposta HTTP", "Reconhecer o que um código de status informa"],
                "blocks": [
                    {"type": "heading", "text": "Uma conversa em dois passos"},
                    {"type": "paragraph", "text": "Toda vez que uma página carrega, o cliente envia uma requisição (request) e o servidor devolve uma resposta (response)."},
                    {"type": "glossary", "term": "HTTP", "definition": "O conjunto de regras que clientes e servidores usam para conversar na web."},
                    {"type": "glossary", "term": "Código de status (status code)", "definition": "Um número na resposta que resume o resultado. 200 significa sucesso, 404 significa não encontrado."},
                    {"type": "callout", "variant": "example", "text": "Digitar um endereço e apertar Enter envia uma requisição GET: 'por favor, me dê esta página'. O servidor responde com a página e o código de status 200."},
                ],
                "quiz": {
                    "title": "Verifique o que você entendeu",
                    "questions": [
                        {"text": "O que o servidor envia de volta ao receber uma requisição?", "options": ["Uma resposta", "Outra requisição", "Um banco de dados"], "answer": 0, "explanation": "Toda requisição é respondida com uma resposta."},
                        {"text": "O que significa o código de status 404?", "options": ["Sucesso", "O servidor é rápido demais", "A página não foi encontrada"], "answer": 2, "explanation": "404 significa que o servidor não encontrou o que foi pedido."},
                        {"text": "HTTP é o conjunto de regras que clientes e servidores usam para se comunicar na web.", "options": ["Verdadeiro", "Falso"], "type": "true_false", "answer": 0, "explanation": "É exatamente isso: uma linguagem comum para requisições e respostas."},
                    ],
                },
            },
        },
    },
    {
        "module": "infrastructure",
        "slug": "scaling-up-and-out",
        "order": 1,
        "content": {
            "en": {
                "title": "When more people arrive: scaling",
                "objectives": [
                    "Explain what happens when a server receives more requests than it can handle",
                    "Tell apart vertical scaling (a bigger machine) and horizontal scaling (more machines)",
                ],
                "blocks": [
                    {"type": "heading", "text": "One server has a limit"},
                    {"type": "paragraph", "text": "Every server can answer only so many requests each second. When more people arrive than that, the extra requests wait or fail, and users see slow pages or errors."},
                    {"type": "glossary", "term": "Capacity", "definition": "How many requests per second a component can handle. Above its capacity, a component is overloaded."},
                    {"type": "glossary", "term": "Scalability", "definition": "The ability of a system to keep working well as the number of users grows."},
                    {"type": "heading", "text": "Two ways to grow"},
                    {"type": "glossary", "term": "Vertical scaling (scaling up)", "definition": "Replacing a server with a more powerful one: more processor, more memory. It is simple, but there is a limit to how big one machine can be, and if it fails everything stops."},
                    {"type": "glossary", "term": "Horizontal scaling (scaling out)", "definition": "Adding more servers that do the same job, so the work is shared. It can grow much further and survives the loss of one server, but needs a way to share the requests among them."},
                    {"type": "callout", "variant": "analogy", "text": "Think of a shop with a single cashier. You can hire a faster cashier (scaling up) or open more checkout lines (scaling out). It is only an analogy: servers are programs running on computers."},
                    {"type": "callout", "variant": "example", "text": "If one server handles 1,000 requests per second and 1,500 arrive, a third of them is lost. Two identical servers sharing the work handle 2,000 per second, so all 1,500 are served."},
                ],
                "quiz": {
                    "title": "Check your understanding",
                    "questions": [
                        {"text": "A server handles 1,000 requests per second and 1,500 arrive. What happens to the extra requests?", "options": ["They are lost or delayed", "The server gets faster", "They are saved for later automatically"], "answer": 0, "explanation": "Above its capacity a server cannot answer everything, so some requests fail or wait."},
                        {"text": "Which option is horizontal scaling?", "options": ["Replacing the server with a more powerful one", "Adding more servers that share the work"], "answer": 1, "explanation": "Horizontal scaling means more machines doing the same job. A more powerful machine is vertical scaling."},
                        {"text": "With vertical scaling, one very powerful server removes the risk of the system stopping if that server fails.", "options": ["True", "False"], "type": "true_false", "answer": 1, "explanation": "A single server is still a single point of failure, however powerful it is. More servers help with that too."},
                    ],
                },
            },
            "pt-BR": {
                "title": "Quando chegam mais pessoas: escalabilidade",
                "objectives": [
                    "Explicar o que acontece quando um servidor recebe mais requisições do que aguenta",
                    "Diferenciar escalabilidade vertical (uma máquina maior) e horizontal (mais máquinas)",
                ],
                "blocks": [
                    {"type": "heading", "text": "Um servidor tem limite"},
                    {"type": "paragraph", "text": "Cada servidor só consegue responder a um certo número de requisições por segundo. Quando chegam mais pessoas do que isso, as requisições extras esperam ou falham, e os usuários veem páginas lentas ou erros."},
                    {"type": "glossary", "term": "Capacidade (capacity)", "definition": "Quantas requisições por segundo um componente consegue atender. Acima da capacidade, o componente fica sobrecarregado."},
                    {"type": "glossary", "term": "Escalabilidade (scalability)", "definition": "A capacidade de um sistema continuar funcionando bem à medida que o número de usuários cresce."},
                    {"type": "heading", "text": "Duas formas de crescer"},
                    {"type": "glossary", "term": "Escalabilidade vertical (vertical scaling, scaling up)", "definition": "Trocar um servidor por outro mais potente: mais processador, mais memória. É simples, mas existe um limite para o tamanho de uma única máquina, e se ela falhar tudo para."},
                    {"type": "glossary", "term": "Escalabilidade horizontal (horizontal scaling, scaling out)", "definition": "Adicionar mais servidores que fazem o mesmo trabalho, para dividir a carga. Cresce muito mais e sobrevive à perda de um servidor, mas precisa de um jeito de repartir as requisições entre eles."},
                    {"type": "callout", "variant": "analogy", "text": "Pense em uma loja com um único caixa. Você pode contratar um caixa mais rápido (escalar na vertical) ou abrir mais filas de atendimento (escalar na horizontal). É só uma analogia: servidores são programas rodando em computadores."},
                    {"type": "callout", "variant": "example", "text": "Se um servidor atende 1.000 requisições por segundo e chegam 1.500, um terço delas se perde. Dois servidores iguais dividindo o trabalho atendem 2.000 por segundo, então todas as 1.500 são atendidas."},
                ],
                "quiz": {
                    "title": "Verifique o que você entendeu",
                    "questions": [
                        {"text": "Um servidor atende 1.000 requisições por segundo e chegam 1.500. O que acontece com as requisições extras?", "options": ["Elas se perdem ou atrasam", "O servidor fica mais rápido", "Elas são guardadas automaticamente para depois"], "answer": 0, "explanation": "Acima da capacidade, o servidor não consegue responder a tudo, então algumas requisições falham ou esperam."},
                        {"text": "Qual opção é escalabilidade horizontal?", "options": ["Trocar o servidor por um mais potente", "Adicionar mais servidores que dividem o trabalho"], "answer": 1, "explanation": "Escalar na horizontal é ter mais máquinas fazendo o mesmo trabalho. Uma máquina mais potente é escalar na vertical."},
                        {"text": "Na escalabilidade vertical, um único servidor muito potente elimina o risco de o sistema parar se esse servidor falhar.", "options": ["Verdadeiro", "Falso"], "type": "true_false", "answer": 1, "explanation": "Um único servidor continua sendo um ponto único de falha, por mais potente que seja. Mais servidores também ajudam nisso."},
                    ],
                },
            },
        },
    },
    {
        "module": "infrastructure",
        "slug": "load-balancer-basics",
        "order": 2,
        "content": {
            "en": {
                "title": "Load balancers: sharing the work",
                "objectives": [
                    "Explain what a load balancer does and where it sits",
                    "Recognize when a system needs one and what it does not solve",
                ],
                "blocks": [
                    {"type": "heading", "text": "Many servers, one front door"},
                    {"type": "paragraph", "text": "Once you have more than one server, clients need a single place to send their requests. Something has to decide which server answers each one."},
                    {"type": "glossary", "term": "Load balancer", "definition": "A component that receives requests and distributes them among several servers, so none of them gets all the work."},
                    {"type": "glossary", "term": "Round robin", "definition": "A simple way to distribute requests: take turns, one server after the other."},
                    {"type": "callout", "variant": "analogy", "text": "Think of the person at the entrance of a restaurant who sends each new group to a free table. The guests do not choose a waiter: the host shares them out. It is only an analogy: a load balancer is software or a device."},
                    {"type": "heading", "text": "Where it fits"},
                    {"type": "list", "items": ["Clients send requests to the load balancer, not to each server.", "The load balancer forwards each request to one of the servers behind it.", "The servers talk to the database as before.", "If a server stops working, the load balancer can stop sending requests to it."]},
                    {"type": "callout", "variant": "note", "text": "A load balancer shares the work between servers, but it does not make the database faster. If every server asks the same database, the database can still become the limit."},
                ],
                "quiz": {
                    "title": "Check your understanding",
                    "questions": [
                        {"text": "What does a load balancer do?", "options": ["It distributes requests among several servers", "It stores the application's data", "It makes a single server more powerful"], "answer": 0, "explanation": "A load balancer receives requests and shares them among the servers behind it."},
                        {"text": "Where does a load balancer usually sit?", "options": ["Between the clients and the servers", "After the database", "Inside the client"], "answer": 0, "explanation": "Clients talk to the load balancer, which forwards requests to the servers."},
                        {"text": "Adding a load balancer and more servers always removes the database as a possible bottleneck.", "options": ["True", "False"], "type": "true_false", "answer": 1, "explanation": "All the servers still use the same database, so it can still be overloaded."},
                    ],
                },
            },
            "pt-BR": {
                "title": "Balanceadores de carga: dividindo o trabalho",
                "objectives": [
                    "Explicar o que um balanceador de carga faz e onde ele fica",
                    "Reconhecer quando um sistema precisa de um e o que ele não resolve",
                ],
                "blocks": [
                    {"type": "heading", "text": "Muitos servidores, uma porta de entrada"},
                    {"type": "paragraph", "text": "Quando existe mais de um servidor, os clientes precisam de um único lugar para enviar as requisições. Alguém precisa decidir qual servidor responde a cada uma."},
                    {"type": "glossary", "term": "Balanceador de carga (load balancer)", "definition": "Um componente que recebe as requisições e as distribui entre vários servidores, para que nenhum deles fique com todo o trabalho."},
                    {"type": "glossary", "term": "Rodízio (round robin)", "definition": "Uma forma simples de distribuir requisições: cada servidor recebe a sua vez, um depois do outro."},
                    {"type": "callout", "variant": "analogy", "text": "Pense na pessoa na entrada de um restaurante que leva cada grupo novo a uma mesa livre. Os clientes não escolhem o garçom: quem recebe divide o atendimento. É só uma analogia: um balanceador de carga é um software ou um equipamento."},
                    {"type": "heading", "text": "Onde ele se encaixa"},
                    {"type": "list", "items": ["Os clientes enviam as requisições ao balanceador, e não a cada servidor.", "O balanceador encaminha cada requisição a um dos servidores que estão atrás dele.", "Os servidores falam com o banco de dados como antes.", "Se um servidor parar de funcionar, o balanceador pode deixar de enviar requisições a ele."]},
                    {"type": "callout", "variant": "note", "text": "Um balanceador de carga divide o trabalho entre os servidores, mas não deixa o banco de dados mais rápido. Se todos os servidores consultam o mesmo banco, ele ainda pode virar o limite."},
                ],
                "quiz": {
                    "title": "Verifique o que você entendeu",
                    "questions": [
                        {"text": "O que faz um balanceador de carga?", "options": ["Distribui as requisições entre vários servidores", "Guarda os dados da aplicação", "Deixa um único servidor mais potente"], "answer": 0, "explanation": "O balanceador de carga recebe as requisições e as divide entre os servidores que estão atrás dele."},
                        {"text": "Onde um balanceador de carga costuma ficar?", "options": ["Entre os clientes e os servidores", "Depois do banco de dados", "Dentro do cliente"], "answer": 0, "explanation": "Os clientes falam com o balanceador, que encaminha as requisições aos servidores."},
                        {"text": "Adicionar um balanceador de carga e mais servidores sempre elimina o banco de dados como possível gargalo.", "options": ["Verdadeiro", "Falso"], "type": "true_false", "answer": 1, "explanation": "Todos os servidores continuam usando o mesmo banco de dados, então ele ainda pode ficar sobrecarregado."},
                    ],
                },
            },
        },
    },
    {
        "module": "infrastructure",
        "slug": "latency-and-bottlenecks",
        "order": 3,
        "content": {
            "en": {
                "title": "Why is it slow? Latency and bottlenecks",
                "objectives": [
                    "Explain what latency is and why a system can be slow even when its servers are idle",
                    "Find the bottleneck of a system: the part that limits everything else",
                ],
                "blocks": [
                    {"type": "heading", "text": "Fast for one person, slow for many"},
                    {"type": "paragraph", "text": "An app can feel instant for one user and struggle when thousands arrive. To fix it, you first need to find out which part is holding everything back."},
                    {"type": "glossary", "term": "Latency", "definition": "The time between sending a request and receiving the answer. Lower is better."},
                    {"type": "glossary", "term": "Throughput", "definition": "How many requests a system completes per second."},
                    {"type": "glossary", "term": "Bottleneck", "definition": "The component that limits the whole system because it is the first to reach its capacity."},
                    {"type": "callout", "variant": "analogy", "text": "Think of a motorway that narrows to one lane at a bridge. However wide the rest of the road is, the cars can only cross as fast as that bridge allows. It is only an analogy: in a system, the 'bridge' is a component such as a database."},
                    {"type": "heading", "text": "The database is a common bottleneck"},
                    {"type": "paragraph", "text": "Adding servers makes the application part faster, but all of them usually ask the same database. Every request that needs data becomes a query, and a database can answer only a limited number of queries per second."},
                    {"type": "callout", "variant": "example", "text": "Two servers can handle 2,000 requests per second, but the database answers 500 queries per second. If every request needs one query, the system as a whole handles about 500 requests per second: the database is the bottleneck."},
                    {"type": "callout", "variant": "note", "text": "The simulator in this app counts how many requests a system can serve, not how long each one takes. It will show you where the bottleneck is, but it does not measure latency."},
                ],
                "quiz": {
                    "title": "Check your understanding",
                    "questions": [
                        {"text": "What is a bottleneck?", "options": ["The component that limits the whole system", "The fastest part of the system", "A type of database"], "answer": 0, "explanation": "The bottleneck is the first part to reach its capacity, so it limits what the whole system can do."},
                        {"text": "Two servers handle 2,000 requests per second, but the database answers only 500 queries per second and each request needs one query. Roughly how many requests per second can the system serve?", "options": ["About 500", "About 2,000", "About 2,500"], "answer": 0, "explanation": "The slowest part decides: with one query per request, the database caps the system at about 500 requests per second."},
                        {"text": "Adding more application servers always makes the whole system faster.", "options": ["True", "False"], "type": "true_false", "answer": 1, "explanation": "If the limit is somewhere else, like the database, more servers do not help."},
                    ],
                },
            },
            "pt-BR": {
                "title": "Por que está lento? Latência e gargalos",
                "objectives": [
                    "Explicar o que é latência e por que um sistema pode ficar lento mesmo com os servidores ociosos",
                    "Encontrar o gargalo de um sistema: a parte que limita todo o resto",
                ],
                "blocks": [
                    {"type": "heading", "text": "Rápido para uma pessoa, lento para muitas"},
                    {"type": "paragraph", "text": "Um app pode parecer instantâneo para um usuário e sofrer quando chegam milhares. Para resolver, primeiro é preciso descobrir qual parte está segurando todo o resto."},
                    {"type": "glossary", "term": "Latência (latency)", "definition": "O tempo entre enviar uma requisição e receber a resposta. Quanto menor, melhor."},
                    {"type": "glossary", "term": "Vazão (throughput)", "definition": "Quantas requisições um sistema conclui por segundo."},
                    {"type": "glossary", "term": "Gargalo (bottleneck)", "definition": "O componente que limita o sistema inteiro porque é o primeiro a atingir a sua capacidade."},
                    {"type": "callout", "variant": "analogy", "text": "Pense em uma rodovia larga que afunila para uma pista só em uma ponte. Por mais larga que seja o resto da estrada, os carros só atravessam tão rápido quanto a ponte permite. É só uma analogia: em um sistema, a 'ponte' é um componente como o banco de dados."},
                    {"type": "heading", "text": "O banco de dados é um gargalo comum"},
                    {"type": "paragraph", "text": "Adicionar servidores deixa a parte da aplicação mais rápida, mas todos eles costumam consultar o mesmo banco de dados. Cada requisição que precisa de dados vira uma consulta, e um banco só consegue responder a um número limitado de consultas por segundo."},
                    {"type": "callout", "variant": "example", "text": "Dois servidores atendem 2.000 requisições por segundo, mas o banco responde a 500 consultas por segundo. Se cada requisição precisa de uma consulta, o sistema todo atende cerca de 500 requisições por segundo: o banco é o gargalo."},
                    {"type": "callout", "variant": "note", "text": "O simulador deste app conta quantas requisições um sistema consegue atender, não quanto tempo cada uma demora. Ele mostra onde está o gargalo, mas não mede a latência."},
                ],
                "quiz": {
                    "title": "Verifique o que você entendeu",
                    "questions": [
                        {"text": "O que é um gargalo?", "options": ["O componente que limita o sistema inteiro", "A parte mais rápida do sistema", "Um tipo de banco de dados"], "answer": 0, "explanation": "O gargalo é a primeira parte a atingir a capacidade, então ele limita o que o sistema todo consegue fazer."},
                        {"text": "Dois servidores atendem 2.000 requisições por segundo, mas o banco de dados responde a só 500 consultas por segundo e cada requisição precisa de uma consulta. Quantas requisições por segundo o sistema atende, aproximadamente?", "options": ["Cerca de 500", "Cerca de 2.000", "Cerca de 2.500"], "answer": 0, "explanation": "A parte mais lenta decide: com uma consulta por requisição, o banco limita o sistema a cerca de 500 requisições por segundo."},
                        {"text": "Adicionar mais servidores de aplicação sempre deixa o sistema inteiro mais rápido.", "options": ["Verdadeiro", "Falso"], "type": "true_false", "answer": 1, "explanation": "Se o limite está em outro lugar, como o banco de dados, mais servidores não ajudam."},
                    ],
                },
            },
        },
    },
    {
        "module": "infrastructure",
        "slug": "caching-basics",
        "order": 4,
        "content": {
            "en": {
                "title": "Caching: answering faster with a shortcut",
                "objectives": [
                    "Explain what a cache is and how it takes work away from the database",
                    "Describe cache hits, misses and the hit ratio, and the trade-offs of caching",
                ],
                "blocks": [
                    {"type": "heading", "text": "Remember the answer instead of asking again"},
                    {"type": "paragraph", "text": "Many requests ask for the same information, like a popular product page. Asking the database every time repeats the same work. A cache keeps recent answers in fast storage close to the application."},
                    {"type": "glossary", "term": "Cache", "definition": "Fast, temporary storage that keeps copies of data that was requested recently or often."},
                    {"type": "glossary", "term": "Cache hit", "definition": "The data was in the cache, so the answer comes back without touching the database."},
                    {"type": "glossary", "term": "Cache miss", "definition": "The data was not in the cache, so the application asks the database."},
                    {"type": "glossary", "term": "Hit ratio", "definition": "The fraction of requests that are cache hits. A ratio of 0.8 means 8 out of 10 requests are answered by the cache."},
                    {"type": "callout", "variant": "analogy", "text": "Think of a cook who keeps the most ordered ingredients on the counter instead of walking to the pantry each time. It is only an analogy: a cache is memory managed by software."},
                    {"type": "callout", "variant": "example", "text": "The database can answer 500 queries per second and 1,500 requests arrive. With a cache that answers 80% of them, only 300 per second reach the database, which is within its limit."},
                    {"type": "heading", "text": "What you give up"},
                    {"type": "list", "items": ["Cached data can be out of date if the original changes.", "A cache costs memory and one more component to run and watch.", "The benefit depends on the hit ratio: a cache that rarely has the answer does little."]},
                ],
                "quiz": {
                    "title": "Check your understanding",
                    "questions": [
                        {"text": "What does a cache hit mean?", "options": ["The answer was found in the cache, without asking the database", "The cache stopped working", "The database was updated"], "answer": 0, "explanation": "A hit means the cache already had the data, so the database does not have to work."},
                        {"text": "1,500 requests per second arrive and the cache has a hit ratio of 0.8. How many requests per second reach the database?", "options": ["300", "1,200", "1,500"], "answer": 0, "explanation": "20% of the requests are misses: 0.2 × 1,500 = 300 per second."},
                        {"text": "Cached data is always identical to what is in the database.", "options": ["True", "False"], "type": "true_false", "answer": 1, "explanation": "A cache holds copies, which can be out of date until they are refreshed."},
                    ],
                },
            },
            "pt-BR": {
                "title": "Cache: respondendo mais rápido com um atalho",
                "objectives": [
                    "Explicar o que é um cache e como ele tira trabalho do banco de dados",
                    "Descrever acertos, erros e a taxa de acerto do cache, e as trocas de usar cache",
                ],
                "blocks": [
                    {"type": "heading", "text": "Lembrar a resposta em vez de perguntar de novo"},
                    {"type": "paragraph", "text": "Muitas requisições pedem a mesma informação, como a página de um produto popular. Consultar o banco de dados toda vez repete o mesmo trabalho. Um cache guarda respostas recentes em um armazenamento rápido, perto da aplicação."},
                    {"type": "glossary", "term": "Cache", "definition": "Armazenamento rápido e temporário que guarda cópias de dados pedidos há pouco tempo ou com frequência."},
                    {"type": "glossary", "term": "Acerto de cache (cache hit)", "definition": "O dado estava no cache, então a resposta volta sem tocar no banco de dados."},
                    {"type": "glossary", "term": "Erro de cache (cache miss)", "definition": "O dado não estava no cache, então a aplicação consulta o banco de dados."},
                    {"type": "glossary", "term": "Taxa de acerto (hit ratio)", "definition": "A fração das requisições que são acertos de cache. Uma taxa de 0,8 significa que 8 de cada 10 requisições são respondidas pelo cache."},
                    {"type": "callout", "variant": "analogy", "text": "Pense em um cozinheiro que deixa os ingredientes mais pedidos na bancada, em vez de ir à despensa a cada vez. É só uma analogia: um cache é memória gerenciada por software."},
                    {"type": "callout", "variant": "example", "text": "O banco de dados responde a 500 consultas por segundo e chegam 1.500 requisições. Com um cache que responde a 80% delas, só 300 por segundo chegam ao banco, o que está dentro do limite dele."},
                    {"type": "heading", "text": "O que você abre mão"},
                    {"type": "list", "items": ["Dados em cache podem ficar desatualizados se o original mudar.", "Um cache custa memória e mais um componente para operar e acompanhar.", "O benefício depende da taxa de acerto: um cache que raramente tem a resposta ajuda pouco."]},
                ],
                "quiz": {
                    "title": "Verifique o que você entendeu",
                    "questions": [
                        {"text": "O que significa um acerto de cache (cache hit)?", "options": ["A resposta foi encontrada no cache, sem consultar o banco de dados", "O cache parou de funcionar", "O banco de dados foi atualizado"], "answer": 0, "explanation": "Um acerto significa que o cache já tinha o dado, então o banco de dados não precisa trabalhar."},
                        {"text": "Chegam 1.500 requisições por segundo e o cache tem taxa de acerto de 0,8. Quantas requisições por segundo chegam ao banco de dados?", "options": ["300", "1.200", "1.500"], "answer": 0, "explanation": "20% das requisições são erros de cache: 0,2 × 1.500 = 300 por segundo."},
                        {"text": "Os dados em cache são sempre idênticos aos que estão no banco de dados.", "options": ["Verdadeiro", "Falso"], "type": "true_false", "answer": 1, "explanation": "O cache guarda cópias, que podem ficar desatualizadas até serem renovadas."},
                    ],
                },
            },
        },
    },
    {
        "module": "infrastructure",
        "slug": "redundancy-and-failover",
        "order": 5,
        "content": {
            "en": {
                "title": "When something breaks: redundancy and failover",
                "objectives": [
                    "Explain what a single point of failure is and how redundancy removes it",
                    "Describe failover: how a system keeps working when one component stops",
                ],
                "blocks": [
                    {"type": "heading", "text": "Everything fails sometimes"},
                    {"type": "paragraph", "text": "Computers crash, disks fill up and networks drop. A reliable system is not one where nothing fails, but one that keeps working when something does."},
                    {"type": "glossary", "term": "Single point of failure", "definition": "A component that, if it stops, takes the whole system down because nothing else can do its job."},
                    {"type": "glossary", "term": "Redundancy", "definition": "Having more than one component able to do the same job, so another can take over if one fails."},
                    {"type": "glossary", "term": "Failover", "definition": "Automatically moving the work from a component that failed to a healthy one."},
                    {"type": "glossary", "term": "Health check", "definition": "A regular test a load balancer makes to know which servers are working, so it stops sending requests to a broken one."},
                    {"type": "callout", "variant": "analogy", "text": "Think of a building with a single lift: when it breaks, nobody gets upstairs. With two lifts, people use the other one. It is only an analogy: in a system, redundant components are copies running on different machines."},
                    {"type": "heading", "text": "How a load balancer helps"},
                    {"type": "list", "items": ["Several servers run the same application behind a load balancer.", "The load balancer checks which servers are healthy.", "If one server fails, the load balancer sends all requests to the others: that is failover.", "Clients notice nothing, as long as the others can take the extra work."]},
                    {"type": "callout", "variant": "note", "text": "The load balancer and the database can be single points of failure too. Making them redundant needs extra techniques, such as replicas, that this course does not simulate yet."},
                ],
                "quiz": {
                    "title": "Check your understanding",
                    "questions": [
                        {"text": "What is a single point of failure?", "options": ["A component that takes the whole system down if it fails", "The only server that is working", "A very fast component"], "answer": 0, "explanation": "If nothing else can do its job, its failure stops the whole system."},
                        {"text": "What is failover?", "options": ["Moving the work from a failed component to a healthy one", "Turning every server off", "Making a backup of a database each night"], "answer": 0, "explanation": "Failover means the work continues on a healthy component after another one fails."},
                        {"text": "Running the application on a single, very powerful server removes the single point of failure.", "options": ["True", "False"], "type": "true_false", "answer": 1, "explanation": "However powerful, one server is still one component that can fail."},
                    ],
                },
            },
            "pt-BR": {
                "title": "Quando algo quebra: redundância e failover",
                "objectives": [
                    "Explicar o que é um ponto único de falha e como a redundância o elimina",
                    "Descrever o failover: como um sistema continua funcionando quando um componente para",
                ],
                "blocks": [
                    {"type": "heading", "text": "Tudo falha de vez em quando"},
                    {"type": "paragraph", "text": "Computadores travam, discos enchem e redes caem. Um sistema confiável não é aquele em que nada falha, e sim o que continua funcionando quando algo falha."},
                    {"type": "glossary", "term": "Ponto único de falha (single point of failure)", "definition": "Um componente que, se parar, derruba o sistema inteiro porque nada mais consegue fazer o trabalho dele."},
                    {"type": "glossary", "term": "Redundância (redundancy)", "definition": "Ter mais de um componente capaz de fazer o mesmo trabalho, para que outro assuma se um falhar."},
                    {"type": "glossary", "term": "Failover", "definition": "Passar automaticamente o trabalho de um componente que falhou para um saudável."},
                    {"type": "glossary", "term": "Verificação de saúde (health check)", "definition": "Um teste regular que o balanceador de carga faz para saber quais servidores estão funcionando e deixar de enviar requisições a um que quebrou."},
                    {"type": "callout", "variant": "analogy", "text": "Pense em um prédio com um único elevador: quando ele quebra, ninguém sobe. Com dois elevadores, as pessoas usam o outro. É só uma analogia: em um sistema, os componentes redundantes são cópias rodando em máquinas diferentes."},
                    {"type": "heading", "text": "Como o balanceador de carga ajuda"},
                    {"type": "list", "items": ["Vários servidores executam a mesma aplicação atrás de um balanceador de carga.", "O balanceador verifica quais servidores estão saudáveis.", "Se um servidor falha, o balanceador envia todas as requisições aos outros: isso é failover.", "Os clientes não percebem nada, desde que os outros aguentem o trabalho extra."]},
                    {"type": "callout", "variant": "note", "text": "O balanceador de carga e o banco de dados também podem ser pontos únicos de falha. Torná-los redundantes exige outras técnicas, como réplicas, que este curso ainda não simula."},
                ],
                "quiz": {
                    "title": "Verifique o que você entendeu",
                    "questions": [
                        {"text": "O que é um ponto único de falha?", "options": ["Um componente que derruba o sistema inteiro se falhar", "O único servidor que está funcionando", "Um componente muito rápido"], "answer": 0, "explanation": "Se nada mais consegue fazer o trabalho dele, a falha dele para o sistema todo."},
                        {"text": "O que é failover?", "options": ["Passar o trabalho de um componente que falhou para um saudável", "Desligar todos os servidores", "Fazer um backup do banco de dados toda noite"], "answer": 0, "explanation": "Failover significa que o trabalho continua em um componente saudável depois que outro falha."},
                        {"text": "Executar a aplicação em um único servidor muito potente elimina o ponto único de falha.", "options": ["Verdadeiro", "Falso"], "type": "true_false", "answer": 1, "explanation": "Por mais potente que seja, um servidor ainda é um único componente que pode falhar."},
                    ],
                },
            },
        },
    },
    {
        "module": "infrastructure",
        "slug": "availability-and-spare-capacity",
        "order": 6,
        "content": {
            "en": {
                "title": "Staying up: availability and spare capacity",
                "objectives": [
                    "Explain availability as the share of time (or requests) a system works",
                    "Explain why redundancy only helps if the remaining components have spare capacity",
                ],
                "blocks": [
                    {"type": "heading", "text": "Measuring \"never down\""},
                    {"type": "glossary", "term": "Availability", "definition": "The share of time a system works as expected, usually written as a percentage. 99% allows about 3.6 days of downtime a year; 99.9% allows about 8.8 hours."},
                    {"type": "paragraph", "text": "Each extra 9 is much harder and more expensive to reach, so teams choose a target that fits what the product really needs."},
                    {"type": "heading", "text": "Redundancy needs room to spare"},
                    {"type": "paragraph", "text": "Having a second server is not enough. When one server fails, the others must be able to take its share of the work on top of their own."},
                    {"type": "glossary", "term": "Spare capacity (N+1)", "definition": "Planning one more component than the load needs, so the system still copes after losing any single one."},
                    {"type": "callout", "variant": "example", "text": "The app receives 1,500 requests per second and each server handles 1,000. Two servers look like enough, but if one fails the other must handle all 1,500 and loses 500. With three servers, losing one still leaves two, which can handle 2,000."},
                    {"type": "callout", "variant": "analogy", "text": "Think of a bus company that keeps one extra bus in the garage. When a bus breaks down, the spare keeps the route running. It is only an analogy: servers are programs, and spare capacity can also come from bigger machines."},
                    {"type": "callout", "variant": "note", "text": "Spare capacity costs money while nothing is failing. Choosing how much to keep is a trade-off between cost and risk."},
                ],
                "quiz": {
                    "title": "Check your understanding",
                    "questions": [
                        {"text": "1,500 requests per second arrive and each server handles 1,000. Two servers share the work. One fails. What happens?", "options": ["The remaining server loses about 500 requests per second", "Everything keeps working with no loss", "The failed server's requests are saved for later"], "answer": 0, "explanation": "The remaining server must take all 1,500 but can only handle 1,000, so about 500 per second are lost."},
                        {"text": "What does N+1 mean?", "options": ["Planning one more component than the load needs", "Having one server per user", "Adding one more database"], "answer": 0, "explanation": "N+1 keeps one spare component so the system copes even after losing one."},
                        {"text": "Adding a second server is always enough to survive the failure of one server.", "options": ["True", "False"], "type": "true_false", "answer": 1, "explanation": "Only if the remaining server has enough capacity for the whole load."},
                    ],
                },
            },
            "pt-BR": {
                "title": "Continuar no ar: disponibilidade e folga de capacidade",
                "objectives": [
                    "Explicar a disponibilidade como a parcela do tempo (ou das requisições) em que um sistema funciona",
                    "Explicar por que a redundância só ajuda se os componentes restantes têm capacidade de sobra",
                ],
                "blocks": [
                    {"type": "heading", "text": "Medindo o \"nunca cair\""},
                    {"type": "glossary", "term": "Disponibilidade (availability)", "definition": "A parcela do tempo em que um sistema funciona como esperado, normalmente escrita em porcentagem. 99% permite cerca de 3,6 dias fora do ar por ano; 99,9% permite cerca de 8,8 horas."},
                    {"type": "paragraph", "text": "Cada 9 a mais é muito mais difícil e caro de alcançar, então as equipes escolhem uma meta que combine com o que o produto realmente precisa."},
                    {"type": "heading", "text": "Redundância precisa de folga"},
                    {"type": "paragraph", "text": "Ter um segundo servidor não basta. Quando um servidor falha, os outros precisam conseguir assumir a parte dele do trabalho além da própria."},
                    {"type": "glossary", "term": "Folga de capacidade (N+1)", "definition": "Planejar um componente a mais do que a carga exige, para o sistema continuar aguentando depois de perder qualquer um deles."},
                    {"type": "callout", "variant": "example", "text": "O app recebe 1.500 requisições por segundo e cada servidor atende 1.000. Dois servidores parecem suficientes, mas se um falhar o outro precisa atender todas as 1.500 e perde 500. Com três servidores, perder um ainda deixa dois, que atendem 2.000."},
                    {"type": "callout", "variant": "analogy", "text": "Pense em uma empresa de ônibus que mantém um ônibus extra na garagem. Quando um quebra, o reserva mantém a linha funcionando. É só uma analogia: servidores são programas, e a folga também pode vir de máquinas maiores."},
                    {"type": "callout", "variant": "note", "text": "A folga de capacidade custa dinheiro enquanto nada está falhando. Escolher quanta manter é uma troca entre custo e risco."},
                ],
                "quiz": {
                    "title": "Verifique o que você entendeu",
                    "questions": [
                        {"text": "Chegam 1.500 requisições por segundo e cada servidor atende 1.000. Dois servidores dividem o trabalho. Um falha. O que acontece?", "options": ["O servidor restante perde cerca de 500 requisições por segundo", "Tudo continua funcionando sem perda", "As requisições do servidor que falhou são guardadas para depois"], "answer": 0, "explanation": "O servidor restante precisa assumir as 1.500, mas só atende 1.000, então cerca de 500 por segundo se perdem."},
                        {"text": "O que significa N+1?", "options": ["Planejar um componente a mais do que a carga exige", "Ter um servidor por usuário", "Adicionar mais um banco de dados"], "answer": 0, "explanation": "N+1 mantém um componente de reserva para o sistema aguentar mesmo depois de perder um."},
                        {"text": "Adicionar um segundo servidor é sempre suficiente para sobreviver à falha de um servidor.", "options": ["Verdadeiro", "Falso"], "type": "true_false", "answer": 1, "explanation": "Só se o servidor restante tiver capacidade para a carga inteira."},
                    ],
                },
            },
        },
    },
    {
        "module": "internet",
        "slug": "what-is-the-internet",
        "order": 1,
        "content": {
            "en": {
                "title": "What is the internet?",
                "objectives": [
                    "Explain the internet as a network of connected networks",
                    "Describe how a message travels between a client and a server in small pieces",
                ],
                "blocks": [
                    {"type": "heading", "text": "A network of networks"},
                    {"type": "paragraph", "text": "A network is a group of computers that can send messages to each other. The internet is the worldwide network that connects millions of these smaller networks: homes, companies, universities and data centers."},
                    {"type": "glossary", "term": "Internet", "definition": "The global network of connected networks that lets any computer reach any other one that is connected to it."},
                    {"type": "glossary", "term": "Packet", "definition": "A small piece of a message. Big messages are split into packets that travel separately and are put back together at the destination."},
                    {"type": "glossary", "term": "Internet service provider (ISP)", "definition": "The company that connects your home or office network to the rest of the internet."},
                    {"type": "callout", "variant": "analogy", "text": "Think of the postal system: a letter goes through local post offices, sorting centers and trucks until it reaches the right address. It is only an analogy: on the internet the 'letters' are packets and the 'post offices' are routers, special devices that pass them along."},
                    {"type": "heading", "text": "Who talks to whom"},
                    {"type": "list", "items": ["A client (like your browser) asks for something.", "A server, a computer that is always on, answers.", "Packets cross many networks to get from one to the other, usually in a fraction of a second.", "The answer travels back the same way."]},
                    {"type": "callout", "variant": "note", "text": "The internet is the network itself. The web, the pages you open in a browser, is only one of the things that run on top of it. Email and video calls use the internet too."},
                ],
                "quiz": {
                    "title": "Check your understanding",
                    "questions": [
                        {"text": "What is the internet?", "options": ["A worldwide network of connected networks", "A single very large computer", "Another name for the web browser"], "answer": 0, "explanation": "The internet connects many smaller networks so that computers can reach each other."},
                        {"text": "What is a packet?", "options": ["A small piece of a message", "A type of server", "A program that shows web pages"], "answer": 0, "explanation": "Messages are split into packets that travel separately and are reassembled at the destination."},
                        {"text": "The web and the internet are exactly the same thing.", "options": ["True", "False"], "type": "true_false", "answer": 1, "explanation": "The web is one service that runs on the internet. Email and video calls use the internet without being the web."},
                    ],
                },
            },
            "pt-BR": {
                "title": "O que é a internet?",
                "objectives": [
                    "Explicar a internet como uma rede de redes conectadas",
                    "Descrever como uma mensagem viaja entre um cliente e um servidor em pedacinhos",
                ],
                "blocks": [
                    {"type": "heading", "text": "Uma rede de redes"},
                    {"type": "paragraph", "text": "Uma rede é um grupo de computadores que conseguem trocar mensagens. A internet é a rede mundial que conecta milhões dessas redes menores: casas, empresas, universidades e data centers."},
                    {"type": "glossary", "term": "Internet", "definition": "A rede global de redes conectadas que permite a qualquer computador alcançar qualquer outro que esteja conectado a ela."},
                    {"type": "glossary", "term": "Pacote (packet)", "definition": "Um pedacinho de uma mensagem. Mensagens grandes são divididas em pacotes que viajam separados e são remontados no destino."},
                    {"type": "glossary", "term": "Provedor de internet (ISP)", "definition": "A empresa que conecta a rede da sua casa ou escritório ao resto da internet."},
                    {"type": "callout", "variant": "analogy", "text": "Pense no correio: uma carta passa por agências locais, centros de triagem e caminhões até chegar ao endereço certo. É só uma analogia: na internet as 'cartas' são pacotes e as 'agências' são roteadores (routers), equipamentos que repassam os pacotes."},
                    {"type": "heading", "text": "Quem fala com quem"},
                    {"type": "list", "items": ["Um cliente (como o seu navegador) pede alguma coisa.", "Um servidor, um computador que fica sempre ligado, responde.", "Os pacotes atravessam várias redes para ir de um ao outro, em geral em uma fração de segundo.", "A resposta volta pelo mesmo caminho."]},
                    {"type": "callout", "variant": "note", "text": "A internet é a rede em si. A web, as páginas que você abre no navegador, é só uma das coisas que funcionam em cima dela. E-mail e chamadas de vídeo também usam a internet."},
                ],
                "quiz": {
                    "title": "Verifique o que você entendeu",
                    "questions": [
                        {"text": "O que é a internet?", "options": ["Uma rede mundial de redes conectadas", "Um único computador gigante", "Outro nome para o navegador"], "answer": 0, "explanation": "A internet conecta muitas redes menores para que os computadores consigam se alcançar."},
                        {"text": "O que é um pacote (packet)?", "options": ["Um pedacinho de uma mensagem", "Um tipo de servidor", "Um programa que mostra páginas da web"], "answer": 0, "explanation": "As mensagens são divididas em pacotes que viajam separados e são remontados no destino."},
                        {"text": "A web e a internet são exatamente a mesma coisa.", "options": ["Verdadeiro", "Falso"], "type": "true_false", "answer": 1, "explanation": "A web é um serviço que funciona na internet. E-mail e chamadas de vídeo usam a internet sem serem a web."},
                    ],
                },
            },
        },
    },
    {
        "module": "internet",
        "slug": "ip-addresses-and-dns",
        "order": 2,
        "content": {
            "en": {
                "title": "Addresses and names: IP and DNS",
                "objectives": [
                    "Explain what an IP address is and why computers need one",
                    "Explain how DNS turns a name like example.com into an address",
                ],
                "blocks": [
                    {"type": "heading", "text": "Every computer needs an address"},
                    {"type": "glossary", "term": "IP address", "definition": "A number that identifies a computer on a network, like 93.184.216.34. Packets use it to find their destination."},
                    {"type": "paragraph", "text": "Numbers are good for computers and hard for people. Nobody wants to type 93.184.216.34 to open a website, so we use names instead."},
                    {"type": "glossary", "term": "Domain name", "definition": "A name people can remember, like example.com, that stands for a server's address."},
                    {"type": "glossary", "term": "DNS (Domain Name System)", "definition": "The internet's phone book: a distributed service that turns a domain name into the IP address of a server."},
                    {"type": "callout", "variant": "analogy", "text": "Think of your phone's contacts: you pick 'Ana' and the phone dials the number. DNS does the same: you type a name and it finds the number. It is only an analogy: DNS is a network of servers that answer these questions."},
                    {"type": "heading", "text": "Opening a website"},
                    {"type": "list", "items": ["You type example.com in the browser.", "The browser asks DNS: what is the IP address of example.com?", "DNS answers with the address.", "The browser sends its request to that address through the internet, and the server answers."]},
                    {"type": "callout", "variant": "note", "text": "In the builder, DNS is drawn on the route between the internet and the server to show this lookup step. In reality the browser asks DNS first and then contacts the server directly."},
                ],
                "quiz": {
                    "title": "Check your understanding",
                    "questions": [
                        {"text": "What does DNS do?", "options": ["Turns a domain name into an IP address", "Stores the data of an app", "Makes a server faster"], "answer": 0, "explanation": "DNS is the phone book of the internet: it finds the address that belongs to a name."},
                        {"text": "What is an IP address?", "options": ["A number that identifies a computer on a network", "A kind of web page", "A password"], "answer": 0, "explanation": "Packets use IP addresses to find where to go."},
                        {"text": "The browser contacts the server first and asks DNS only afterwards.", "options": ["True", "False"], "type": "true_false", "answer": 1, "explanation": "It needs the address first, so it asks DNS before contacting the server."},
                    ],
                },
            },
            "pt-BR": {
                "title": "Endereços e nomes: IP e DNS",
                "objectives": [
                    "Explicar o que é um endereço IP e por que os computadores precisam de um",
                    "Explicar como o DNS transforma um nome como example.com em um endereço",
                ],
                "blocks": [
                    {"type": "heading", "text": "Todo computador precisa de um endereço"},
                    {"type": "glossary", "term": "Endereço IP (IP address)", "definition": "Um número que identifica um computador em uma rede, como 93.184.216.34. Os pacotes usam esse número para achar o destino."},
                    {"type": "paragraph", "text": "Números são bons para computadores e difíceis para pessoas. Ninguém quer digitar 93.184.216.34 para abrir um site, então usamos nomes."},
                    {"type": "glossary", "term": "Nome de domínio (domain name)", "definition": "Um nome que as pessoas conseguem lembrar, como example.com, e que representa o endereço de um servidor."},
                    {"type": "glossary", "term": "DNS (Domain Name System)", "definition": "A lista telefônica da internet: um serviço distribuído que transforma um nome de domínio no endereço IP de um servidor."},
                    {"type": "callout", "variant": "analogy", "text": "Pense nos contatos do celular: você escolhe 'Ana' e o telefone disca o número. O DNS faz o mesmo: você digita um nome e ele encontra o número. É só uma analogia: o DNS é uma rede de servidores que respondem a essas perguntas."},
                    {"type": "heading", "text": "Abrindo um site"},
                    {"type": "list", "items": ["Você digita example.com no navegador.", "O navegador pergunta ao DNS: qual é o endereço IP de example.com?", "O DNS responde com o endereço.", "O navegador envia o pedido a esse endereço pela internet, e o servidor responde."]},
                    {"type": "callout", "variant": "note", "text": "No construtor, o DNS aparece no caminho entre a internet e o servidor para mostrar essa etapa de consulta. Na realidade, o navegador pergunta ao DNS primeiro e depois fala direto com o servidor."},
                ],
                "quiz": {
                    "title": "Verifique o que você entendeu",
                    "questions": [
                        {"text": "O que o DNS faz?", "options": ["Transforma um nome de domínio em um endereço IP", "Guarda os dados de um app", "Deixa um servidor mais rápido"], "answer": 0, "explanation": "O DNS é a lista telefônica da internet: ele encontra o endereço que pertence a um nome."},
                        {"text": "O que é um endereço IP?", "options": ["Um número que identifica um computador em uma rede", "Um tipo de página da web", "Uma senha"], "answer": 0, "explanation": "Os pacotes usam endereços IP para saber para onde ir."},
                        {"text": "O navegador fala primeiro com o servidor e só depois pergunta ao DNS.", "options": ["Verdadeiro", "Falso"], "type": "true_false", "answer": 1, "explanation": "Ele precisa do endereço antes, então pergunta ao DNS antes de falar com o servidor."},
                    ],
                },
            },
        },
    },
]
