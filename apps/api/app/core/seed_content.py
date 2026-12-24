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
]
