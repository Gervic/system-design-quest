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
]
