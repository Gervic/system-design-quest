# System Design Quest

**Product Requirements Document (PRD) e arquitetura técnica — v1.1**  
**Data:** 22 de dezembro de 2026  
**Status:** Escopo inicial consolidado; decisões técnicas sujeitas a validação durante o desenvolvimento.

> **Learn by understanding. Master by building.**

---

## 1. Resumo executivo

O **System Design Quest** será uma aplicação web de aprendizagem gamificada que ensina como sistemas tecnológicos funcionam e como projetá-los. O aluno começa sem conhecimento prévio, aprende conceitos fundamentais, resolve desafios, constrói arquiteturas visuais e simula o comportamento dos sistemas que criou.

A experiência combinará:

- Conteúdo educacional multimídia, produzido com auxílio de IA.
- Progressão por carreira e missões narrativas.
- Um **Architecture Builder**, que começa guiado e evolui para construção livre.
- Um **Simulation Engine** para experimentar decisões de engenharia.
- Um **AI Mentor** adaptável ao nível e ao desempenho do aluno.
- Aprendizagem em português e inglês desde o início.

### Hipótese central do produto

Aprender arquitetura torna-se mais concreto quando o aluno pode visualizar, construir, experimentar e justificar decisões, em vez de apenas consumir explicações teóricas.

### Objetivo imediato

Construir um projeto de portfólio tecnicamente sólido e pedagogicamente interessante. A possibilidade de comercialização futura é desejável, mas não é o objetivo que deve orientar o escopo inicial.

---

## 2. Visão do produto

**Proposta de valor:** aprender System Design construindo sistemas reais, enfrentando desafios de engenharia e descobrindo as consequências das próprias decisões arquiteturais.

O produto terá quatro pilares principais:

| Pilar | O que entrega |
|---|---|
| Learning | Ensina conceitos do zero com explicações visuais e progressivas. |
| Gamification | Cria progressão, objetivos, desafios e conquistas. |
| Building | Permite construir arquiteturas usando componentes visuais. |
| Simulation | Permite experimentar cenários e observar consequências. |

O **AI Mentor** será uma camada transversal que estimula o raciocínio do aluno e ajuda a refletir sobre as decisões.

### Princípios do produto

1. Ensinar antes de exigir aplicação complexa.
2. Priorizar compreensão e raciocínio em vez de memorização.
3. Permitir erros sem penalizar excessivamente o aluno.
4. Avaliar decisões conforme requisitos e trade-offs, não por uma única arquitetura considerada correta.
5. Começar simples e revelar complexidade gradualmente.
6. Manter as simulações didáticas transparentes sobre suas hipóteses e limitações.
7. Usar IA como apoio, não como única fonte de verdade ou responsável pelas regras do produto.

---

## 3. Decisões de produto aprovadas

| Dimensão | Decisão |
|---|---|
| Público de longo prazo | Iniciantes em tecnologia, Data Engineers, Analytics Engineers e desenvolvedores experientes. |
| Público inicial do MVP | Pessoas sem conhecimento prévio de tecnologia. |
| Plataforma | Aplicação web, com prioridade inicial para desktop. |
| Idiomas iniciais | Português e inglês; arquitetura preparada para outros idiomas. |
| Identidade visual | Híbrida: amigável nas lições e mais técnica no simulador e no builder. |
| Formato pedagógico | Misto: texto, ilustrações, vídeos, animações e interações. |
| Gamificação | Híbrida: missões dentro de uma progressão de carreira. |
| Architecture Builder | Híbrido: guiado, assistido e livre. |
| AI Mentor | Adaptável: paciente no início e progressivamente mais desafiador. |
| Produção de conteúdo | Gerada com auxílio de IA, com validação e aprovação antes da publicação. |
| Provedor de IA para geração de conteúdo | **Anthropic Claude**. |
| Provedor do AI Mentor | Ainda não definido; deverá ser configurável e independente do gerador de conteúdo. |
| Simulação | Motor determinístico, independente de LLM. |
| Objetivo atual | Projeto de portfólio para aprender e demonstrar competências de engenharia. |

---

## 4. Público-alvo e personas

Embora o produto tenha três públicos de longo prazo, o primeiro MVP será projetado para iniciantes absolutos.

### 4.1 Persona principal — The Tech Explorer

**Perfil:** pessoa curiosa sobre tecnologia, sem experiência ou com conhecimento muito básico.

**Necessidades:**

- Entender conceitos sem precisar conhecer jargões antecipadamente.
- Ver exemplos concretos, analogias e diagramas.
- Aprender no próprio ritmo.
- Receber feedback sem se sentir penalizada por errar.
- Perceber sua evolução.

**Principal dificuldade:** materiais de System Design frequentemente pressupõem que o aluno já sabe o que são servidor, API, banco de dados, rede e outros conceitos fundamentais.

### 4.2 Personas futuras

**The Data Engineer:** deseja compreender sistemas de dados, processamento distribuído, streaming, batch e arquitetura de plataformas de dados.

**The Experienced Developer:** deseja dominar decisões arquiteturais, trade-offs, sistemas distribuídos, confiabilidade e entrevistas de System Design.

### 4.3 Trilhas de aprendizagem de longo prazo

1. **Tech Foundations:** fundamentos de computadores, internet, aplicações, bancos de dados e infraestrutura.
2. **Data Systems Engineering:** data pipelines, batch, streaming, processamento distribuído, data lakes, warehouses, orquestração e modelagem de dados.
3. **Advanced System Design:** sistemas distribuídos, microservices, consistência, fault tolerance, escalabilidade, observabilidade e arquitetura avançada.

As trilhas compartilharão um núcleo de conceitos. Um conceito como cache será ensinado no núcleo comum e depois aplicado a contextos web, distribuídos e de dados, evitando conteúdo duplicado.

---

## 5. Progressão do aluno e gamificação

A progressão será apresentada como uma carreira. Missões específicas representarão os problemas que o aluno precisa resolver para avançar.

### 5.1 Etapas da carreira

1. **Tech Explorer:** descobre como computadores, internet, aplicações e sistemas funcionam.
2. **Junior Engineer:** identifica componentes e constrói aplicações simples.
3. **Software Engineer:** aprende escalabilidade, performance, bancos de dados e comunicação entre sistemas.
4. **Senior Engineer:** trabalha com sistemas distribuídos, confiabilidade e arquitetura de dados.
5. **Solution Architect:** projeta sistemas completos considerando custo, disponibilidade, segurança e escalabilidade.

A carreira representa evolução de aprendizagem, não uma certificação profissional.

### 5.2 Narrativa

A narrativa proposta usa uma empresa fictícia, **Nexora Technologies**. O aluno começa como Tech Explorer e recebe missões conforme a empresa cresce e enfrenta problemas técnicos.

Exemplo de primeira sequência:

- Mission 01: Connect to the Internet.
- Mission 02: Your First Server.
- Mission 03: Store Your Data.

A narrativa deve justificar o aprendizado, não ser apenas decorativa.

### 5.3 Mecânicas de gamificação

- XP por atividades concluídas.
- Níveis e progressão de carreira.
- Missões e desafios desbloqueáveis.
- Conquistas e badges.
- Histórico de evolução.
- Streak diário em versão futura.
- Ranking e multiplayer fora do MVP.

**Princípio de pontuação:** premiar decisões coerentes com os requisitos do sistema e a capacidade de justificar trade-offs. Não premiar simplesmente a quantidade de componentes adicionados.

### 5.4 Dimensões de avaliação arquitetural

Pesos iniciais ilustrativos, ajustáveis por missão:

| Dimensão | Peso inicial | Pergunta orientadora |
|---|---:|---|
| Requirement satisfaction | 25% | A arquitetura atende aos requisitos? |
| Performance | 20% | Ela responde adequadamente à demanda? |
| Reliability | 20% | Como se comporta diante de falhas? |
| Cost and complexity | 20% | Evita complexidade e custo desnecessários? |
| Decision justification | 15% | O aluno explica os trade-offs? |

Os critérios e pesos devem ser específicos para cada missão. Uma arquitetura simples pode receber pontuação maior do que uma solução excessivamente complexa.

---

## 6. Modelo pedagógico

### 6.1 Learning loop

Cada unidade de aprendizagem poderá percorrer seis etapas:

1. **Discover:** introduzir um problema ou conceito.
2. **Understand:** explicar seu funcionamento com exemplos visuais e analogias.
3. **Practice:** verificar compreensão com exercícios curtos.
4. **Build:** aplicar o conhecimento na arquitetura.
5. **Simulate:** experimentar o comportamento da solução.
6. **Reflect:** explicar decisões e receber feedback.

Nem toda lição precisa incluir todas as etapas. Um conceito simples pode exigir apenas explicação e exercício; uma missão arquitetural pode utilizar o ciclo inteiro.

### 6.2 Exemplo pedagógico — Load Balancing

| Etapa | Atividade |
|---|---|
| Discover | O que é um Load Balancer? |
| Understand | Como distribui requisições entre servidores? |
| Practice | Identificar quando utilizá-lo. |
| Build | Adicionar um Load Balancer à arquitetura. |
| Simulate | Aumentar as requisições e observar os servidores. |
| Reflect | Por que escolheu essa solução? Quais limitações permanecem? |

### 6.3 Formatos de conteúdo

- `TEXT`: explicação textual.
- `ANALOGY`: analogia com situações cotidianas.
- `IMAGE`: ilustração explicativa.
- `DIAGRAM`: diagrama arquitetural.
- `VIDEO`: demonstração em vídeo.
- `INTERACTIVE`: interação com componentes.
- `QUIZ`: questionário.
- `CHALLENGE`: desafio prático.

### 6.4 Princípio de linguagem

O aplicativo será multilíngue. Em português, os termos técnicos relevantes devem aparecer também em inglês, por exemplo: “balanceador de carga (Load Balancer)” e “escalabilidade horizontal (Horizontal Scaling)”. Isso aproxima o aluno da documentação técnica e do vocabulário utilizado em entrevistas.

---

## 7. Currículo

O currículo completo será amplo, mas o MVP cobrirá somente a primeira jornada de fundamentos.

### 7.1 Level 1 — Technology Foundations

**Prioridade do MVP.**

| Unidade | Conteúdo | Exemplo de aprendizagem |
|---|---|---|
| 1. Computers | CPU, RAM, Storage, OS | O que acontece quando um programa é executado? |
| 2. Internet | Networks, IP, DNS, TCP/IP | Como um computador encontra um servidor? |
| 3. Web | HTTP, HTTPS, Requests, Responses | O que acontece quando se abre um site? |
| 4. Applications | Client, Server, API | Como um aplicativo conversa com o servidor? |
| 5. Databases | SQL, NoSQL, Storage | Onde e como os dados são armazenados? |
| 6. Infrastructure | Servers, Cloud, Containers | Onde as aplicações são executadas? |

### 7.2 Level 2 — Core System Design

| Unidade | Conteúdo |
|---|---|
| 7. Scalability | Vertical scaling e horizontal scaling |
| 8. Load Balancing | Distribuição de requisições |
| 9. Caching | Cache strategies e Redis |
| 10. Data Management | Indexes, Replication, Sharding |
| 11. Communication | Synchronous e Asynchronous |
| 12. Messaging | Queues, Pub/Sub e Event-driven Architecture |
| 13. Reliability | Fault tolerance, redundancy e failover |
| 14. Performance | Latency, throughput e bottlenecks |

### 7.3 Level 3 — Advanced System Design

| Unidade | Conteúdo |
|---|---|
| 15. Distributed Systems | CAP theorem, consistency, consensus |
| 16. Microservices | Service discovery, gateways, communication |
| 17. Data Architecture | Data lakes, warehouses, lakehouse |
| 18. Data Processing | Batch, streaming, Spark, Kafka |
| 19. Data Engineering | ETL/ELT, orchestration e pipelines |
| 20. Observability | Logs, metrics, traces |
| 21. Security | Authentication, authorization e encryption |
| 22. Architecture Patterns | CQRS, event sourcing e outros padrões |

### 7.4 Especialização futura — Data Systems Engineering

A trilha de dados abordará data pipelines, batch processing, streaming, Kafka, Spark, processamento distribuído, data lakes, data warehouses, lakehouse, orquestração, modelagem de dados, qualidade e confiabilidade de pipelines.

---

## 8. Missões do MVP

O primeiro MVP terá cinco missões progressivas.

| Missão | Desafio | Principal aprendizado |
|---|---|---|
| 01. How the Internet Works | Fazer dois computadores se comunicarem | Internet, IP, DNS, HTTP |
| 02. Build Your First App | Construir uma aplicação simples | Client, Server, API, Database |
| 03. Handle the Traffic | Suportar crescimento de usuários | Scaling, Load Balancing |
| 04. Make It Faster | Melhorar performance | Latency, Cache, Database |
| 05. Never Go Down | Lidar com falhas | Redundancy, Availability, Failover |

### Projeto final do MVP

O aluno deverá projetar uma aplicação web capaz de suportar crescimento, responder adequadamente às requisições e lidar com falhas básicas.

A quinta missão é uma introdução à confiabilidade; não exigirá conhecimentos avançados de sistemas distribuídos.

### Estrutura padrão de uma missão

1. Story: contexto e problema.
2. Learning objectives: o que será aprendido.
3. Tutorial: explicação dos conceitos necessários.
4. Challenge: exercício de aplicação.
5. Build: construção da solução.
6. Simulation: teste do sistema.
7. Review: avaliação das decisões.
8. Reward: XP, conquistas e desbloqueio de novos conteúdos.

---

## 9. Architecture Builder

O Builder é uma das funcionalidades centrais do produto. A complexidade deve aumentar conforme o aluno aprende.

### 9.1 Três níveis de interação

**Level 1 — Guided Building**

O aluno recebe uma arquitetura parcialmente montada e precisa posicionar componentes ou completar conexões. Exemplo: `Client → API Server → Database`. O sistema oferece dicas e explica cada componente.

**Level 2 — Assisted Building**

O aluno recebe requisitos e escolhe componentes e conexões. O sistema sinaliza problemas e solicita justificativas.

**Level 3 — Free Architecture Design**

O aluno recebe um problema e projeta livremente a arquitetura. A avaliação considera requisitos, trade-offs e resultados de simulação; não existe necessariamente uma única resposta correta.

### 9.2 Component Library inicial

| Categoria | Componentes do MVP |
|---|---|
| Client | Browser, Mobile App |
| Network | Internet, DNS |
| Application | API Server |
| Infrastructure | Server, Load Balancer |
| Storage | SQL Database |
| Performance | Cache |
| Messaging | Message Queue |
| Processing | Background Worker |

Cada componente terá representação visual, descrição, finalidade, limitações, propriedades configuráveis e conexões permitidas.

### 9.3 Regras do Builder

- O frontend poderá impedir conexões inválidas durante a construção.
- O backend deverá sempre validar a arquitetura recebida.
- O modelo de arquitetura será independente da biblioteca visual.
- O sistema deverá salvar e recuperar arquiteturas.
- A versão inicial poderá salvar uma arquitetura por projeto; versionamento avançado e comparação ficam como evolução P1.

---

## 10. Simulation Engine

O simulador transforma decisões abstratas em experimentos. O aluno constrói uma arquitetura, executa um cenário, observa resultados e altera a solução.

### 10.1 Escopo inicial

- Tráfego e requisições por segundo.
- Capacidade dos componentes.
- Utilização e sobrecarga.
- Efeito simplificado de cache.
- Identificação de gargalos.
- Falha básica de componentes.
- Comparação antes/depois.

### 10.2 Evoluções posteriores

- Latência por componente e fim a fim.
- Throughput e taxa de erro.
- Disponibilidade e redundância.
- Tamanho de filas e tempo de processamento.
- Custos didáticos estimados.
- Processamento assíncrono.

### 10.3 Contrato do simulador

O simulador recebe:

1. Arquitetura construída.
2. Cenário de execução.
3. Parâmetros da simulação.

E devolve status, métricas, gargalos identificados, hipóteses consideradas e recomendações didáticas.

### 10.4 Princípios técnicos

- Determinístico: mesma entrada e mesma versão do motor devem produzir o mesmo resultado.
- Independente de LLM.
- Explicável: o sistema deve mostrar por que identificou um gargalo.
- Versionado: resultados devem registrar a versão do motor.
- Didático: deixar explícito que os cálculos são simplificações, não benchmarks de produção.

O exemplo de capacidade utilizado no brainstorming — como servidores com capacidade hipotética de 1.500 req/s e uma redução de demanda pelo cache — é apenas um protótipo conceitual. Esses números não são benchmarks e deverão ser substituídos por parâmetros documentados por cenário.

---

## 11. AI Mentor — professor adaptativo

O AI Mentor utilizará uma abordagem socrática. Em vez de entregar imediatamente a resposta, fará perguntas progressivas para desenvolver o raciocínio.

### Exemplo

Aluno: “Adicionei Redis para melhorar a performance.”

Mentor:

1. Qual gargalo você está tentando resolver?
2. Como sabe que o banco de dados é responsável pela lentidão?
3. O que acontece quando os dados em cache ficam desatualizados?
4. Como a aplicação se comportará se o Redis ficar indisponível?

### Contexto que o mentor deverá conhecer

1. Nível atual do aluno.
2. Conceitos já ensinados.
3. Requisitos da missão.
4. Arquitetura construída.
5. Resultados da simulação.
6. Tentativas e respostas relevantes do aluno.

### Comportamento adaptativo

- Iniciante: amigável, paciente e explicativo; usa analogias.
- Intermediário: faz perguntas de diagnóstico e pede justificativas.
- Avançado: questiona trade-offs, requisitos não funcionais e casos de falha.

O provedor do AI Mentor ainda não está definido. Ele deverá ser independente do provedor de geração de conteúdo.

A IA não será a fonte única da avaliação técnica. Regras determinísticas e rubricas definidas pelo produto serão responsáveis pela validação básica; o mentor complementará a reflexão e a explicação.

---

## 12. AI Content Engine — Anthropic Claude

### 12.1 Decisão aprovada

**Anthropic Claude será o provedor de IA para geração de conteúdo educacional.** Essa decisão substitui a proposta anterior de utilizar OpenAI no módulo de geração.

A escolha não implica que o AI Mentor também precise utilizar Anthropic. Os dois casos de uso permanecerão independentes.

### 12.2 Conteúdos que poderão ser gerados

- Lições e explicações.
- Analogias para iniciantes.
- Quizzes e alternativas.
- Explicações de respostas incorretas.
- Desafios e cenários.
- Exemplos contextualizados.
- Traduções e localizações para português e inglês.

### 12.3 Pipeline de geração e publicação

```mermaid
flowchart TD
    A[Learning Objectives] --> B[Approved Knowledge Sources]
    B --> C[Anthropic Claude API]
    C --> D[Structured JSON Output]
    D --> E[Pydantic and Schema Validation]
    E --> F{Valid?}
    F -->|No| G[Regenerate or Review]
    G --> C
    F -->|Yes| H[Educational Quality Checks]
    H --> I[Editorial Review]
    I --> J[Publish Versioned Content]
    J --> K[Learning Application]
```

### 12.4 Princípio de governança

A IA pode produzir rascunhos, mas não deve publicar automaticamente conteúdo educacional sem validação. A estrutura curricular, os objetivos pedagógicos, as regras de simulação e as rubricas de avaliação devem ser controlados pelo produto.

O MVP deverá ter uma interface administrativa simples para:

1. Escolher tópico, nível, idioma e objetivos de aprendizagem.
2. Solicitar geração à Anthropic.
3. Validar a estrutura recebida.
4. Visualizar e editar o rascunho.
5. Aprovar e publicar uma versão.
6. Consultar histórico e fontes utilizadas.

### 12.5 Exemplo de entrada

```json
{
  "topic": "load_balancing",
  "level": "beginner",
  "language": "pt-BR",
  "learning_objectives": [
    "Explain what a load balancer does",
    "Understand why multiple servers are useful"
  ],
  "content_types": [
    "text",
    "analogy",
    "quiz",
    "challenge"
  ]
}
```

### 12.6 Exemplo de saída estruturada

```json
{
  "title": "Understanding Load Balancers",
  "objective": "Understand request distribution",
  "explanation": "...",
  "analogy": "...",
  "common_mistakes": [],
  "quiz": [],
  "challenge": {},
  "references": []
}
```

A resposta deverá ser compatível com um schema validado. A aplicação deverá tratar recusas, respostas incompletas, erros de API e falhas de validação.

### 12.7 Configuração

Variáveis de ambiente previstas:

```env
ANTHROPIC_API_KEY=...
ANTHROPIC_MODEL=...
```

O identificador do modelo deve ser configurável, não codificado diretamente. A chave deverá permanecer somente no backend e em um gerenciador de segredos no ambiente de deploy.

### 12.8 Integração Python — exemplo conceitual

```python
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

response = client.messages.create(
    model=os.environ["ANTHROPIC_MODEL"],
    max_tokens=4000,
    messages=[
        {
            "role": "user",
            "content": "Generate a beginner lesson about load balancing."
        }
    ],
    # Add the Anthropic structured-output configuration supported
    # by the selected model and SDK version, using the lesson schema.
)
```

Este é um esqueleto de integração, não código pronto para produção. A configuração exata de Structured Outputs, os modelos compatíveis e a versão do SDK deverão ser confirmados na documentação oficial da Anthropic no momento da implementação.

---

## 13. Requisitos funcionais

Prioridades: **P0** = obrigatório no MVP; **P1** = importante após o primeiro fluxo funcional; **P2** = evolução futura.

### 13.1 Onboarding e identidade

| ID | Requisito | Prioridade |
|---|---|---|
| FR-001 | Criar conta e autenticar usuário | P0 |
| FR-002 | Selecionar português ou inglês | P0 |
| FR-003 | Registrar nível inicial de conhecimento | P0 |
| FR-004 | Criar perfil e atribuir carreira inicial | P0 |
| FR-005 | Alterar idioma e preferências | P1 |

**Critérios de aceitação:** um novo usuário consegue começar a primeira missão; idioma permanece salvo; aluno consegue retomar de onde parou.

### 13.2 Learning Engine

| ID | Requisito | Prioridade |
|---|---|---|
| FR-010 | Exibir trilhas, módulos e lições | P0 |
| FR-011 | Renderizar conteúdo multimídia | P0 |
| FR-012 | Apresentar quizzes e exercícios | P0 |
| FR-013 | Explicar respostas incorretas | P0 |
| FR-014 | Salvar progresso automaticamente | P0 |
| FR-015 | Oferecer revisão de conceitos | P1 |
| FR-016 | Adaptar exercícios às dificuldades | P1 |

### 13.3 Gamification Engine

| ID | Requisito | Prioridade |
|---|---|---|
| FR-020 | Atribuir XP por atividades concluídas | P0 |
| FR-021 | Controlar nível e carreira | P0 |
| FR-022 | Desbloquear missões | P0 |
| FR-023 | Desbloquear conquistas | P1 |
| FR-024 | Manter histórico de XP | P0 |
| FR-025 | Implementar streak diário | P2 |
| FR-026 | Criar rankings | P2 |

### 13.4 Architecture Builder

| ID | Requisito | Prioridade |
|---|---|---|
| FR-030 | Exibir biblioteca de componentes | P0 |
| FR-031 | Adicionar componentes ao canvas | P0 |
| FR-032 | Conectar componentes | P0 |
| FR-033 | Validar conexões permitidas | P0 |
| FR-034 | Oferecer construção guiada | P0 |
| FR-035 | Permitir canvas livre | P0 |
| FR-036 | Salvar arquiteturas | P0 |
| FR-037 | Criar versões de arquiteturas | P1 |
| FR-038 | Comparar arquiteturas | P1 |
| FR-039 | Exportar diagramas | P1 |

### 13.5 Simulation Engine

| ID | Requisito | Prioridade |
|---|---|---|
| FR-040 | Executar cenários de tráfego | P0 |
| FR-041 | Simular limites de capacidade | P0 |
| FR-042 | Identificar gargalos | P0 |
| FR-043 | Simular efeito de cache | P0 |
| FR-044 | Simular falha de componentes | P0 |
| FR-045 | Comparar resultados antes/depois | P0 |
| FR-046 | Calcular custos didáticos estimados | P1 |
| FR-047 | Simular filas e processamento assíncrono | P1 |

### 13.6 AI Mentor

| ID | Requisito | Prioridade |
|---|---|---|
| FR-050 | Conhecer contexto da missão | P0 |
| FR-051 | Conhecer nível do aluno | P0 |
| FR-052 | Oferecer explicações adaptativas | P0 |
| FR-053 | Formular perguntas socráticas | P0 |
| FR-054 | Fornecer dicas progressivas | P0 |
| FR-055 | Avaliar justificativas por rubricas | P1 |
| FR-056 | Recomendar revisão de conceitos | P1 |
| FR-057 | Manter histórico de conversas | P1 |

### 13.7 AI Content Engine

| ID | Requisito | Prioridade |
|---|---|---|
| FR-060 | Gerar conteúdo a partir de objetivos pedagógicos | P0 |
| FR-061 | Gerar quizzes e explicações | P0 |
| FR-062 | Gerar analogias e exemplos | P0 |
| FR-063 | Gerar versões em diferentes idiomas | P0 |
| FR-064 | Validar estrutura do conteúdo | P0 |
| FR-065 | Manter versões e histórico de geração | P0 |
| FR-066 | Gerar ilustrações e recursos visuais | P1 |
| FR-067 | Permitir revisão e publicação | P0 |

---

## 14. Regras de negócio

- **BR-001 — Progressão:** uma missão só é desbloqueada quando seus pré-requisitos são cumpridos. Pré-requisitos devem ser configuráveis.
- **BR-002 — XP:** a mesma atividade não pode conceder XP repetidamente de forma indevida. O registro deve ser idempotente.
- **BR-003 — Aprendizagem:** o aluno pode errar e tentar novamente; o sistema deve explicar e orientar.
- **BR-004 — Arquitetura:** uma solução não será inadequada apenas por diferir da referência. A avaliação considera requisitos e trade-offs.
- **BR-005 — Simulação:** a mesma entrada e versão do motor devem produzir o mesmo resultado.
- **BR-006 — IA:** a IA não pode alterar XP, desbloquear missões ou modificar diretamente resultados do simulador.
- **BR-007 — Conteúdo:** conteúdo gerado por IA passa por validação estrutural e revisão antes da publicação.
- **BR-008 — Idiomas:** idioma da interface é independente do idioma do conteúdo educacional.
- **BR-009 — Versionamento:** conteúdo publicado e regras de simulação devem ter versão identificável para permitir reprodução e auditoria.

---

## 15. Arquitetura técnica proposta

### 15.1 Estratégia arquitetural

Adotar um **monólito modular**, não microservices, no MVP. O sistema ainda terá poucos usuários e um domínio relativamente pequeno. Serviços independentes aumentariam a complexidade operacional sem benefício proporcional.

Os módulos serão separados no código, mas inicialmente executados dentro de uma aplicação FastAPI. Serviços externos especializados, como Anthropic e Supabase, serão acessados por adaptadores.

### 15.2 Stack proposta

| Camada | Tecnologia | Responsabilidade |
|---|---|---|
| Frontend | Next.js + TypeScript | Interface, navegação e experiência web |
| UI | Tailwind CSS | Design system e componentes |
| Architecture Builder | React Flow (`@xyflow/react`) | Canvas, nós e conexões |
| Backend | Python + FastAPI | APIs e regras de negócio |
| Database | PostgreSQL | Usuários, conteúdo, progresso e arquiteturas |
| Managed services | Supabase | PostgreSQL gerenciado, autenticação e armazenamento, conforme escolha final |
| Content generation | Anthropic Claude API | Geração educacional estruturada |
| AI Mentor | Provider configurável | Interação contextual; provedor pendente |
| Simulation Engine | Python | Simulação determinística |
| Internationalization | next-intl | Português e inglês |
| Validation | Pydantic + JSON Schema | Contratos e validação de dados |
| ORM | SQLAlchemy | Persistência relacional |
| Migrations | Alembic | Evolução do schema |
| Tests | Pytest, Vitest e Playwright | Testes unitários, frontend e E2E |
| CI/CD | GitHub Actions | Integração e entrega contínuas |
| Local environment | Docker Compose | Ambiente de desenvolvimento |

A escolha entre Supabase Auth e outra solução de autenticação permanece tecnicamente aberta até validar o fluxo de autenticação entre Next.js e FastAPI. Se Supabase Auth for usado, o backend deverá validar os tokens e aplicar autorização no servidor; não confiar apenas no estado do frontend.

### 15.3 Arquitetura de alto nível

```mermaid
flowchart TD
    USER[Student / Browser] --> WEB[Next.js Frontend]
    WEB --> AUTH[Authentication]
    WEB --> API[FastAPI Backend]

    API --> LEARN[Learning Module]
    API --> GAME[Gamification Module]
    API --> ARCH[Architecture Module]
    API --> SIM[Simulation Engine]
    API --> AI[AI Services]

    LEARN --> DB[(PostgreSQL)]
    GAME --> DB
    ARCH --> DB
    SIM --> DB
    AI --> DB

    AI --> ANTH[Anthropic Claude API]
    AI --> MENTOR[Configurable Mentor Provider]
    API --> STORAGE[Object Storage]
```

### 15.4 Responsabilidades dos módulos

| Módulo | Responsabilidade |
|---|---|
| Learning | Conteúdo, lições, exercícios e progresso |
| Gamification | XP, níveis, conquistas e recompensas |
| Missions | Requisitos, pré-requisitos e conclusão de missões |
| Architecture | Projetos, componentes, conexões e validações |
| Simulation | Cenários, cálculos e resultados |
| AI Content | Geração, validação, revisão e publicação de conteúdo usando Anthropic |
| AI Mentor | Conversa contextual com o aluno, com provedor independente |
| Analytics | Eventos de aprendizagem e métricas do produto |

### 15.5 Builder: modelo de arquitetura

O React Flow será somente a representação visual. A arquitetura persistida será um grafo independente da biblioteca.

Exemplo conceitual:

```json
{
  "schema_version": "1.0",
  "nodes": [
    {
      "id": "client_01",
      "type": "client",
      "position": {"x": 100, "y": 200},
      "config": {}
    },
    {
      "id": "server_01",
      "type": "application_server",
      "position": {"x": 350, "y": 200},
      "config": {"capacity_rps": 1500}
    },
    {
      "id": "database_01",
      "type": "sql_database",
      "position": {"x": 600, "y": 200},
      "config": {}
    }
  ],
  "edges": [
    {"id": "edge_01", "source": "client_01", "target": "server_01"},
    {"id": "edge_02", "source": "server_01", "target": "database_01"}
  ]
}
```

O backend validará a existência dos componentes, conexões permitidas, componentes obrigatórios, requisitos da missão e parâmetros válidos.

### 15.6 Simulation Engine: organização sugerida

```text
simulation/
├── models/
│   ├── architecture.py
│   ├── scenario.py
│   └── result.py
├── components/
│   ├── application_server.py
│   ├── load_balancer.py
│   ├── cache.py
│   └── database.py
├── engine/
│   ├── graph_analyzer.py
│   ├── capacity_calculator.py
│   ├── latency_calculator.py
│   └── fault_simulator.py
└── evaluator/
    ├── requirements.py
    └── scoring.py
```

### 15.7 AI Services: organização sugerida

```text
ai/
├── providers/
│   ├── base.py
│   └── anthropic_provider.py
├── content/
│   ├── content_generator.py
│   ├── content_validator.py
│   ├── prompt_builder.py
│   └── localization.py
├── mentor/
│   ├── mentor_service.py
│   ├── prompt_builder.py
│   └── response_evaluator.py
└── schemas/
    ├── lesson.py
    ├── quiz.py
    ├── challenge.py
    └── mentor_response.py
```

O módulo de conteúdo usará o adaptador Anthropic. O módulo de mentor terá seu próprio adaptador e configuração de provedor.

---

## 16. Modelo de dados inicial

A persistência será predominantemente relacional. JSONB será usado onde houver estrutura flexível, especialmente arquiteturas e blocos de conteúdo.

### 16.1 Entidades principais

| Domínio | Tabelas propostas |
|---|---|
| Identity | `users`, `profiles` |
| Curriculum | `tracks`, `modules`, `lessons` |
| Content | `content_versions`, `content_sources`, `generation_jobs` |
| Assessment | `quizzes`, `quiz_questions`, `quiz_attempts` |
| Missions | `missions`, `mission_requirements`, `evaluation_rubrics` |
| Progress | `user_progress`, `mission_progress`, `lesson_progress` |
| Gamification | `xp_events`, `achievements`, `user_achievements` |
| Architecture | `components`, `architecture_projects`, `architecture_versions` |
| Simulation | `scenarios`, `simulation_runs`, `simulation_metrics` |
| AI | `mentor_sessions`, `mentor_messages` |
| Analytics | `learning_events` |

### 16.2 Decisões de modelagem

- **Conteúdo:** guardar versões. Uma aula publicada não deve mudar silenciosamente quando nova geração de IA ocorrer.
- **Arquiteturas:** guardar nós e conexões em JSONB, mantendo metadados relacionais.
- **Progresso:** manter estado atual e histórico de eventos relevantes.
- **XP:** manter eventos imutáveis com referência à atividade que originou a recompensa.
- **Simulações:** persistir parâmetros de entrada, versão do motor e resultado.
- **IA:** registrar versão de prompt, modelo/provedor, contexto relevante, resposta e custo estimado, respeitando privacidade e retenção mínima necessária.
- **Segurança:** considerar Row-Level Security onde fizer sentido, além de autorização obrigatória no backend.

### 16.3 Relacionamentos conceituais

```mermaid
erDiagram
    USERS ||--|| PROFILES : has
    PROFILES ||--o{ USER_PROGRESS : owns
    TRACKS ||--o{ MODULES : contains
    MODULES ||--o{ LESSONS : contains
    MODULES ||--o{ MISSIONS : contains
    USERS ||--o{ MISSION_PROGRESS : completes
    MISSIONS ||--o{ MISSION_PROGRESS : tracks
    USERS ||--o{ XP_EVENTS : earns
    USERS ||--o{ ARCHITECTURE_PROJECTS : creates
    ARCHITECTURE_PROJECTS ||--o{ ARCHITECTURE_VERSIONS : contains
    ARCHITECTURE_VERSIONS ||--o{ SIMULATION_RUNS : executes
    USERS ||--o{ MENTOR_SESSIONS : starts
    MENTOR_SESSIONS ||--o{ MENTOR_MESSAGES : contains
```

---

## 17. APIs iniciais

A proposta inicial é REST API versionada.

| Método | Endpoint | Responsabilidade |
|---|---|---|
| GET | `/api/v1/tracks` | Consultar trilhas |
| GET | `/api/v1/missions` | Consultar missões desbloqueadas |
| GET | `/api/v1/lessons/{id}` | Buscar lição |
| POST | `/api/v1/lessons/{id}/complete` | Registrar conclusão |
| POST | `/api/v1/quizzes/{id}/attempts` | Registrar tentativa |
| GET | `/api/v1/profile/progress` | Consultar evolução |
| GET | `/api/v1/components` | Listar componentes |
| POST | `/api/v1/architectures` | Criar arquitetura |
| PUT | `/api/v1/architectures/{id}` | Atualizar arquitetura |
| POST | `/api/v1/simulations/run` | Executar simulação |
| POST | `/api/v1/mentor/messages` | Interagir com mentor |
| POST | `/api/v1/admin/content/generate` | Gerar conteúdo com Anthropic |

Os endpoints administrativos devem ter autorização específica e não ficar acessíveis a usuários comuns.

---

## 18. Organização do repositório

```text
system-design-quest/
├── apps/
│   ├── web/
│   │   ├── src/
│   │   │   ├── app/
│   │   │   ├── components/
│   │   │   ├── features/
│   │   │   │   ├── learning/
│   │   │   │   ├── missions/
│   │   │   │   ├── builder/
│   │   │   │   ├── simulator/
│   │   │   │   ├── gamification/
│   │   │   │   └── mentor/
│   │   │   ├── i18n/
│   │   │   └── lib/
│   │   └── tests/
│   └── api/
│       ├── app/
│       │   ├── api/
│       │   ├── core/
│       │   ├── modules/
│       │   │   ├── learning/
│       │   │   ├── missions/
│       │   │   ├── gamification/
│       │   │   ├── architecture/
│       │   │   ├── simulation/
│       │   │   └── ai/
│       │   ├── database/
│       │   └── main.py
│       └── tests/
├── packages/
│   └── contracts/
├── content/
│   ├── curriculum/
│   ├── schemas/
│   └── references/
├── infrastructure/
│   └── docker/
├── .github/
│   └── workflows/
├── docker-compose.yml
└── README.md
```

`packages/contracts` concentrará contratos JSON compartilhados entre frontend e backend, como definições de nós, conexões, missões e resultados de simulação. Isso reduz divergências entre as aplicações.

---

## 19. Requisitos não funcionais

### Segurança

- Chaves e segredos de APIs apenas no backend.
- Autenticação e autorização verificadas no servidor.
- Isolamento de dados entre usuários.
- Rate limiting para chamadas de IA.
- Validação de entradas e limites de tamanho para conversas.
- Nunca executar código enviado pelo usuário ou gerado pelo modelo.
- Proteger endpoints administrativos.

### Integridade e persistência

- Migrations versionadas.
- Transações para progresso e XP.
- Operações idempotentes.
- Backups do banco.
- Versionamento de conteúdo e motor de simulação.

### Qualidade

- Testes unitários para Simulation Engine.
- Testes de integração para APIs.
- Testes E2E das missões.
- Avaliações automatizadas para conteúdo gerado.
- Testes para respostas inconsistentes e erros de IA.

### Acessibilidade e usabilidade

- Interface responsiva, com prioridade para desktop.
- Navegação por teclado.
- Labels acessíveis.
- Diagramas acompanhados de descrições textuais.
- Linguagem adequada a iniciantes.

### Observabilidade

- Logs estruturados.
- Monitoramento de erros e latência.
- Métricas de chamadas, latência e custo de IA.
- Rastreamento dos fluxos principais de aprendizagem.
- Registro da versão do prompt/modelo utilizada na geração de conteúdo.

---

## 20. Métricas de sucesso do produto

| Indicador | O que mede |
|---|---|
| Lesson completion rate | Se os alunos conseguem terminar as lições |
| Mission completion rate | Se conseguem resolver os desafios |
| Learning retention | Se lembram dos conceitos após alguns dias |
| Architecture improvement | Se conseguem melhorar uma arquitetura após feedback |
| Simulation attempts | Se experimentam diferentes soluções |
| Decision justification | Se conseguem explicar suas decisões |

Um indicador especialmente relevante será a evolução da qualidade arquitetural entre a primeira e a última tentativa de uma missão. Ele demonstra aprendizagem, não apenas consumo de conteúdo.

---

## 21. Riscos e mitigação

| Risco | Mitigação |
|---|---|
| Conteúdo incorreto gerado por IA | Fontes aprovadas, schema, validação, avaliação e revisão editorial |
| Simulador simplificado demais | Explicitar hipóteses, limites e escopo pedagógico |
| Builder complexo para iniciantes | Começar com construção guiada |
| Custos elevados de IA | Limites, cache, prompts enxutos e monitoramento de custo |
| Escopo excessivo | Priorizar uma única trilha e cinco missões |
| Gamificação prejudicar aprendizagem | Premiar compreensão e justificativas, não somente velocidade |
| Complexidade técnica excessiva | Monólito modular e evolução gradual |
| Dependência de fornecedor de IA | Adaptadores e contratos internos independentes do provedor |

---

## 22. Escopo do MVP

### 22.1 Funcionalidades incluídas

| Funcionalidade | Escopo MVP |
|---|---|
| Cadastro e perfil | Sim |
| Idiomas português e inglês | Sim |
| Trilha Tech Foundations | Sim |
| Lições multimídia | Sim |
| Questionários | Sim |
| Missões narrativas | Sim |
| XP, carreira e progressão | Sim |
| Architecture Builder guiado e livre básico | Sim |
| Catálogo inicial de componentes | Sim |
| Simulação de tráfego, capacidade e falhas básicas | Sim |
| Feedback baseado em regras | Sim |
| AI Mentor contextual limitado | Sim; provedor a definir |
| Geração de conteúdo via Anthropic | Sim |
| Validação e aprovação administrativa | Sim |
| Histórico de arquiteturas | Sim |
| Outras trilhas completas | Não; futuro |
| Ranking e multiplayer | Não; futuro |
| Simulações distribuídas avançadas | Não; futuro |
| Integração com cloud real | Não; futuro |

### 22.2 Fora do MVP

- Substituir uma graduação ou formação completa.
- Ensinar programação em profundidade.
- Executar aplicações reais em cloud.
- Reproduzir fielmente sistemas distribuídos em escala de produção.
- Cobrir todas as especializações de System Design.
- Implementar multiplayer ou ranking competitivo.

---

## 23. Roadmap de implementação

O desenvolvimento deve ocorrer em entregas verticais. Cada etapa deve resultar em uma funcionalidade utilizável e testável.

| Fase | Entrega | Resultado esperado |
|---|---|---|
| 1. Foundation | Projeto, interface, autenticação e banco | Aplicação inicial executável |
| 2. Learning Engine | Lições, conteúdo multilíngue e quizzes | Aluno consegue aprender e registrar progresso |
| 3. Gamification | XP, níveis e missões | Progressão funcional |
| 4. Architecture Builder | Canvas, componentes e conexões | Aluno consegue construir arquitetura |
| 5. Simulation Engine | Capacidade, gargalos e falhas | Aluno consegue testar arquitetura |
| 6. AI Integration | Anthropic Content Generator e AI Mentor | Geração controlada e feedback contextual |
| 7. MVP Release | Cinco missões integradas e testes | Primeira jornada completa |

**Recomendação:** não esperar todas as fases para integrar frontend e backend. Cada funcionalidade deverá ser entregue de ponta a ponta. Por exemplo, na fase de Learning Engine, já deve ser possível abrir uma lição, responder um exercício, salvar o resultado e visualizar o progresso.

---

## 24. Critérios de conclusão do MVP

- [ ] Um novo usuário consegue criar sua conta e selecionar o idioma.
- [ ] O usuário consegue iniciar e completar uma lição.
- [ ] O sistema registra progresso e XP.
- [ ] O usuário consegue completar uma missão guiada.
- [ ] O usuário consegue construir uma arquitetura com componentes visuais.
- [ ] O backend valida a arquitetura.
- [ ] O simulador executa pelo menos três cenários diferentes.
- [ ] O sistema apresenta gargalos e explicações.
- [ ] O AI Mentor questiona decisões considerando a arquitetura e a missão.
- [ ] O gerador produz uma lição estruturada usando Anthropic e valida seu conteúdo.
- [ ] O conteúdo está disponível em português e inglês.
- [ ] Testes automatizados cobrem os principais fluxos.

---

## 25. Primeiro vertical slice: Mission 02 — Build Your First Web Application

A primeira prova de conceito completa deve demonstrar o ciclo central de aprendizagem, sem depender da implementação do currículo inteiro.

### O que o aluno fará

1. Aprender o que são Client, Server e Database.
2. Entender como uma requisição HTTP funciona.
3. Responder a três perguntas.
4. Construir uma arquitetura conectando os componentes.
5. Executar uma simulação simplificada.
6. Receber questionamentos do AI Mentor.
7. Ganhar XP e completar a missão.

### O que será desenvolvido

- Uma tela de lição.
- Um quiz funcional.
- Um Architecture Builder inicial.
- Uma primeira versão do Simulation Engine.
- Uma integração contextual com AI Mentor.
- Um mecanismo de progresso e XP.

Esta missão permitirá validar a experiência essencial do produto: aprender um conceito, aplicá-lo, observar consequências e refletir sobre decisões.

---

## 26. Próximas atividades recomendadas

1. Congelar este PRD como baseline inicial do projeto.
2. Desenhar wireframes das telas principais.
3. Definir o schema inicial do PostgreSQL e os contratos JSON.
4. Criar o repositório GitHub e a estrutura dos projetos.
5. Configurar ambiente local com Docker Compose.
6. Implementar a primeira missão de ponta a ponta.
7. Adicionar Anthropic para gerar a primeira lição estruturada.
8. Testar a experiência com alguns usuários iniciantes e ajustar a pedagogia.

### Decisões ainda pendentes

- Provedor e modelo do AI Mentor.
- Solução final de autenticação (Supabase Auth ou alternativa).
- Hospedagem e estratégia de deploy do MVP.
- Modelo Anthropic específico a utilizar; manter configurável e verificar compatibilidade com Structured Outputs na implementação.
- Fonte de conhecimento/referências aprovadas para geração de conteúdo.
- Pesos finais das rubricas de avaliação por missão.
- Design system e wireframes definitivos.

---

## 27. Referências técnicas oficiais

As versões e capacidades devem ser confirmadas novamente no momento da implementação.

- [Anthropic API documentation](https://docs.anthropic.com/)
- [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python)
- [Next.js documentation](https://nextjs.org/docs)
- [React Flow documentation](https://reactflow.dev/)
- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [Supabase documentation](https://supabase.com/docs)
- [PostgreSQL documentation](https://www.postgresql.org/docs/)
- [Pydantic documentation](https://docs.pydantic.dev/)
- [next-intl documentation](https://next-intl.dev/)

---

## 28. Histórico de versões

| Versão | Alteração |
|---|---|
| v0.1 | Brainstorming inicial: público, aprendizagem, gamificação, currículo e simulador. |
| v0.2 | Decisões de público iniciante, múltiplos idiomas, carreira híbrida, builder híbrido e web app. |
| v1.0 | Consolidação do PRD, requisitos funcionais, regras de negócio, arquitetura técnica, modelo de dados e roadmap. |
| v1.1 | Anthropic Claude definida como provedora de geração de conteúdo; AI Mentor permanece independente e com provedor pendente. |

---

**Documento de referência do projeto System Design Quest.**  
Este PRD é um baseline vivo: mudanças de escopo, tecnologia ou regras de negócio devem ser registradas em novas versões.
