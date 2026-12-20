# Speaker grid

Every guest on the module is asked the same six questions, and the seventh is
for you alone. There are four guests this term, in Weeks 3, 6, 9 and 12, and in
the spring you choose a project partly from what is written here.

Write each answer in your own words while it is fresh, the same day.

## Week 3, Friday 9 October

Speaker: Shiyamalaraj Kandasamy - PhD Candidate, Lecturer in Computing
Organisation: School of Computing, University of Buckingham (research in partnership with Flintec, a load cell manufacturer)

1. What is your field?

Quality engineering in high-precision manufacturing, statistical process control, data science, machine learning, process mining

2. How do you use machine learning?

Defect prediction (pass/fail classification), quality prediction, anomaly detection (process drift), root cause analysis, clustering (rerun vs rework), process mining, sequence mining

Defect prediction and clustering are the parts he has actually done. Quality prediction, anomaly detection and root cause analysis are the opportunities he is targeting, and sequence mining is in progress.

3. What data do you use, and how do you clean it?

15 years of Flintec production data, including:
- Machine shop: serial number, material properties, machines used, operators, outcome (pass/fail)
- Production records: job cards, shifts, machine breakdowns and services
- Operator-logged events (tool breaks, alarms, end of shift) alongside inspection measurements
- Timestamped test records for each stage (serial number, timestamp, stage)

Rejects weren't recorded, so he inferred them by comparing generated serial numbers with scanned ones. Missing machine and operator data for rejected parts was filled in from the rest of the batch (an assumption). Because job cards link to many shifts, he could only match groups of machines to groups of serial numbers.

For the journey data, he standardised date formats and merged "sibling" tables, where old and new systems recorded the same visit seconds apart. He checked with IT teams about tables that overwrite old records. Process mining derived the intended path for each part number, and each serial number got a fitness score (0-1) for how far it deviated, which is used to filter out good product. Each journey was turned into a sequence of ordered stage codes, and each transition was labelled as expected, upstream rework or same-stage rerun.

To separate rerun from rework: a part repeated straight away at the same workstation is a rerun. Otherwise, the time between repeats at each workstation is clustered into two groups (k = 2) and the midpoint is used as a threshold, with a minimum number of data points required. Reruns are removed and only the latest result is kept.

4. What does your pipeline look like?

Factory: Procurement -> Machine shop -> QA -> Heat treatment -> Surface treatment -> Strain gauge manufacturing -> Gaging -> Assembly

One product's journey: SG application -> Wiring -> Pre-stress -> TCZero -> Calibration (with rework loops back to the same or earlier stages, or scrap)

Data pipeline: Raw database tables -> Pre-processing -> Process mining (intended path) -> Fitness score -> Sequence extraction -> Transition labelling -> Rerun/rework clustering -> Sequence mining -> Classification and root cause analysis (planned) -> Findings documented in Flintec's ISO 9001 system

5. How do you check your results, and change what you do?

Machine shop classifiers were measured with accuracy, true positive rate, true negative rate and F1 score. Accuracy was 0.98, but the true positive rate was only 0.05-0.25 (Bayesian reached 0.40 but with 0.63 accuracy), and SMOTE didn't help. He found a 2% reject rate and no features separating passes from fails: distance to the 25th nearest neighbour was about 0, and isolated points didn't have higher reject rates. He dropped this experiment and designed new ones.

He plotted a dimension against operator-logged events, the nominal value and the specification limits. There were abnormal shifts after tool changes and an alarm, but the dataset is too small, so more data is being collected before he advises the company.

Factory staff told him that not every repeat is a rework, which led him to add the rerun/rework step. He validated the process-mined intended paths against Flintec's documentation. The fitness score histogram showed about 49% of parts close to 1, and he has since improved the pipeline. Sequence mining results are judged by support and confidence; early results are probably wrong and are being redone on the cleaned sequences. He uses generative AI only to validate his code and checks it line by line before relying on it.

6. Who do you have to explain all this to?

Flintec (management, process and IT teams, process engineers), shop-floor staff and quality engineers who would need to trust and use the models, the research community (publishing needs proof on general open datasets), his students

7. Could I see myself doing this work, and why?

No. The part that appealed to me most was when he designed a solution after spotting the root issue, such as separating reruns from reworks. I enjoy problem-solving when the problem is well defined, like a maths question, and I like the sense of accomplishment with each step of progress and the excitement of finding a solution. However, much of his work was cleaning data. I believe data is hard to fix because the devices that collect it need to be set up when the factory and its pipeline are first built, so fixing it means making a lot of assumptions based on background knowledge, like filling in missing machine and operator data. As an indecisive and hesitant person, I don't feel comfortable making assumptions when the cost of getting it wrong is this high. I'm mostly fine with slow progress, depending on deadlines, as long as each step is meaningful and helps me plan what to do next. But I prefer technical work and feel uncomfortable talking to unfamiliar people, so having to chase factory teams for data, as he has been doing since April, would put me off. I would rather work on cleaner, more general problems that are easier to solve.

## Week 6

Speaker: Dr Adam Keane - Senior Research Associate
Organisation: The Alan Turing Institute (Project Bluebird, with NATS and the University of Exeter)

1. What is your field?

AI safety and assurance for safety-critical systems, air traffic control (aviation), digital twins, data science

2. How do you use machine learning?

- Probabilistic trajectory generation (functional PCA, Gaussian mixture models)
- Adaptive real-time trajectory prediction (surrogate model)
- AI agents to control aircraft:
  - rules-based (Hawk, Bond)
  - optimisation (Falcon)
  - reinforcement learning (LAgent, d2mav)
- Explainability (Shapley values, sensitivity analysis, surrogate models, counterfactuals)
- Out-of-distribution detection (nearest neighbours, GMM density)
- LLMs to design training scenarios

3. What data do you use, and how do you clean it?

- Radar: position, altitude, speed, heading, squawk code
- Clearances: vertical instructions, vectors, route following, speed control
- Flight data: callsign, aircraft type, filed route, origin and destination
- Airspace configuration: sector shape, bandbox status, waypoints
- Weather forecasts: pressure bands by latitude, longitude and altitude, used to infer wind vectors

Data comes from NATS and the Met Office. A separate team of data wranglers cleans it in multiple steps and makes it uniform; the speaker didn't know the details. Data quality is checked for accuracy, completeness, consistency, validity, uniqueness and timeliness. The checks look for outliers, duplicates, contradictory values, sensor or annotation errors and stale data.

4. What does your pipeline look like?

Real en-route airspace data -> Cleaning and processing -> Digital twin data handler (weather, airspace, procedures, aircraft) + probabilistic trajectory generation -> AI agent via REST API -> Metrics, visualisation and logs -> Human-in-the-loop assessment -> Feedback

Deployment path: Lab (digital twin) -> Performance metrics -> Human-in-the-loop trials -> Operational explainability -> Digital twin validation -> Assurance case and ODD -> Regulator

5. How do you check your results, and change what you do?

- Performance metrics:
  - minimum separation of 5 NM laterally and 1,000 ft vertically, safe over a 10–20 minute horizon
  - sector discipline
  - being expeditious; unnecessary clearances count as faults
- Human-in-the-loop trials:
  - agents sit an adapted version of the 5-month controller basic training course (Medway sector, 39 objectives)
  - 3 held-back exams are marked by controllers on a 4-point scale, then moderated
  - Hawk failed rounds 1 and 2, was updated after controllers' feedback, and passed round 3; safety was the hardest competency
- Digital twin validation:
  - predicted and real distributions are compared with Wasserstein distance, KS statistic, KL divergence and QQ plots
  - the failure target is <1×10⁻⁹ to 1×10⁻³ per flight hour, depending on use
  - a live shadow trial was run
- Operational design domain: flags out-of-distribution situations at runtime, such as storms or emergency aircraft.
- Assurance case: property claims are selected from EASA's objectives for the system's level of AI autonomy, and each claim is backed by evidence.

6. Who do you have to explain all this to?

Air traffic controllers (users and assessors), NATS, regulators (EASA), government, the public, other researchers and model developers

7. Could I see myself doing this work, and why?

I'm not sure. The part I found most interesting was building the AI agents, but I would need to learn all of the skills involved thoroughly. The speaker stressed that domain knowledge matters most. I'm fine with a subject close to computer science, like maths, but I would prefer to work in my own field of study rather than air traffic control. The pace also matters: the project is still far from deployment after a year and a half, so it could easily need another 18 months. I'd accept that if I were paid and could see progress, but not as an unpaid personal project unless it ran alongside a job. Most of all, I would be very uncomfortable with the responsibility, since failures in this system could cost lives. I would step back from it unless I was the only one who could do it.

## Week 9

Speaker: Akshata Sawant - Developer Advocate (previously MuleSoft integration developer; author)
Organisation: Salesforce

1. What is your field?

CRM / enterprise SaaS, agentic AI, integration (MuleSoft), developer relations / technical marketing

2. How do you use machine learning?

LLM-powered AI agents (Agentforce) for customer service, sales, IT/HR help, Slack onboarding. Agents built from natural-language prompts. Claude Code with Salesforce skills for development. LLM outputs (probabilistic) combined with core-system business rules (deterministic), e.g. the LLM says "18% discount would be competitive" but the core system says "your maximum is 15%".

3. What data do you use, and how do you clean it?

Customer CRM data and metadata: objects, fields, relationships, rules, permissions, business logic, security, analytics (250 petabytes of customer data and metadata). Data comes from many sources (e.g. Amazon, legacy banking data warehouses). Demo data was restaurant records: cuisine, rating, address, phone, menu.

Data 360 (Informatica, MuleSoft, Tableau, Metadata Platform) integrates and harmonises data from different systems into a single source of truth, then cleans and transforms it, because agents hallucinate on poor data. Salesforce Guardian masks PII before anything goes to external LLMs (Anthropic, OpenAI, Google, etc.), with zero data retention. No detailed cleaning methods were given.

4. What does your pipeline look like?

Platform: Many data sources -> Data 360 (integration, federation, harmonisation) -> Customer 360 apps and workflows (Sales, Service, Marketing, etc.) -> Agentforce agents -> AIforce interfaces (Claudeforce, Slackforce, Coworker, Headless Toolkit) -> user
All LLM calls go through Salesforce Guardian -> external LLM -> back to the agent

Agent: user prompt -> agent router -> subagent (e.g. General FAQ, Find An Expert In Slack, Ambiguous Question, Off Topic) -> actions -> response card

Agent development life cycle: describe agent in a prompt -> edit agent script, model, knowledge base (RAG) -> preview -> save / commit version -> deploy -> new version

5. How do you check your results, and change what you do?

Agents are tested in the builder's Preview, refined with the Agent Optimizer, and saved as new versions before deploying again. Evals were mentioned as part of the agent life cycle, but no specific metrics were given. Deterministic data and rules from core systems override probabilistic answers. Weaker models need more detailed prompts to avoid hallucinating.

Results are measured as business outcomes, e.g. Heathrow 90% of queries resolved by its agent, PenFed 75% of IT requests resolved autonomously, Southwest 7x return on investment, CVS calls 12% shorter, F1 50% faster service responses. Continuous training, regression and security are also handled behind the scenes.

6. Who do you have to explain all this to?

Enterprise customers (e.g. McLaren F1, FedEx, Heathrow, KPMG, Pearson), including customers hesitant to take agents into production; product managers and engineers at Salesforce; the developer community (YouTube, livestreams, Trailblazer Community on Slack, Dreamforce, TDX); interviewers, who expect candidates to justify AI-built solutions; students and universities

7. Could I see myself doing this work, and why?

Yes, I lean towards seeing myself in this field, either designing tools that help people create agents or building agents for companies. The direction the talk pointed towards matches how I've always imagined AI: building software to improve people's lives. What attracts me is creating something with my own hands, and software is easier and cheaper to make than a physical product. Seeing Salesforce skills and plugins in Claude Code build an agent was exciting, because it would help people without a coding background. It also showed me that agents aren't rocket science. I'd rather work alongside AI than try to match it at writing code. Still, I agree I need the fundamentals and enough code to understand what it builds and to write concise prompts. Her point that the workload has increased rather than decreased opened my view. Part of me is put off by it, but I know that reaction shouldn't stop me, and I'm excited to see how far technology goes in my lifetime. That said, I wouldn't choose a customer-facing role like Forward Deployed Engineer. I don't enjoy dealing with unfamiliar people or convincing stubborn ones. I'll keep improving my communication, but I'd avoid jobs that put it first. I also find the CRM data side boring, because I'm indecisive and dislike making assumptions when pre-processing data.

## Week 12

Speaker: Marlin Ranasinghe - Machine Learning Engineer, part of the founding team that built the Starling Assistant
Organisation: Starling Bank

1. What is your field?

Machine learning engineering, agentic AI, foundational AI, model inference, AI infrastructure, digital banking

2. How do you use machine learning?

Spending Intelligence (answers spending questions with graphs), Scam Intelligence (flags warning signs in marketplace listings), Starling Assistant (an LLM agent that carries out banking tasks, e.g. creating savings spaces and moving money), fraud detection

Uses off-the-shelf models such as Gemini for general tasks, and its own post-trained models for specialised ones, e.g. picking out the merchant category from a question.

3. What data do you use, and how do you clean it?

Customer messages, transactions, merchant categories, time periods, account and card details, balances, savings spaces, marketplace listings shared by customers

Data cleaning was not covered. The closest step was turning a customer's question into structured fields (merchant category and time period) to find the right transactions. Contracts stop third-party model providers from training on Starling's data.

4. What does your pipeline look like?

Customer request -> Agent runner -> Model (system prompt + chat history + available tools) -> Tool call -> Customer confirms in the app (for actions such as transfers) -> Tool engine -> Banking environment -> Result back to the model -> Reply to customer

The loop repeats if the model needs more than one tool.

5. How do you check your results, and change what you do?

Constrained decoding makes sure tool calls have a valid format, but cannot tell if the right tool or values were chosen. Customers therefore confirm actions such as transfers before they run. Idempotency keys stop the same transaction happening twice.

Usage is tracked: 280k+ sessions, 720k+ tool calls and 22% week-on-week returning customers.

Turning every API directly into a tool caused the agent to make mistakes, so they switched to fewer, broader tools based on "agent stories". This means less chaining between tools and fewer chances to go wrong. They also moved from MCP to their own native tools to support hidden parameters, confirmations, tool versions and controlled errors.

He also described trace-driven development, which other companies use but Starling does not: Production agent -> Trace capture -> Judge -> Eval generator -> Optimiser -> Pull request -> Human review

6. Who do you have to explain all this to?

Starling customers (clear confirmation screens before an action), the MCP Apps working group (raised the problem of showing UI on mobile), colleagues (internal demo), university students

7. Could I see myself doing this work, and why?

Yes. Everything he mentioned closely matches what we learned in our other module, and the class already knew most of what he taught, so I would feel confident and comfortable taking this job. When it comes to AI, I much prefer designing solutions to cleaning data, so nothing in the talk really put me off and it kept me interested. I would be nervous about an agent making mistakes with people's real money. However, the problem is narrowed down to something very niche, so the AI can be trained to perform very well compared with a more general-purpose AI, and I'm not too worried. I don't have a strong preference about the type of workplace. What I really care about is whether there is a sufficient amount of data for the model to be effective.