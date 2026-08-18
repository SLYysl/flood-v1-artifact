# Citation audit

Checked 2026-08-19. Each retained entry was matched against an arXiv abstract
page, an author-lab proceedings record, or a publisher DOI. The summaries below
are paraphrases used to bound the comparison; they are not quotations.

## Speculative execution and speculative tool execution

### `sohi1995multiscalar`

- **Record:** Gurindar S. Sohi, Scott E. Breach, and T. N. Vijaykumar,
  “Multiscalar Processors,” 1995, DOI `10.1145/223982.224451`.
- **Verified at:** <https://research.cs.wisc.edu/arch/uwarch-wiki2/index.php/PubsUWArch/B2hd-DBLPconfiscaSohiBV95>
  and <https://doi.org/10.1145/223982.224451>.
- **Use:** establishes a processor precedent for speculative execution of
  task-sized regions; it does not establish Flood's agent protocol.

### `nichols2025spectools`

- **Record:** Daniel Nichols, Prajwal Singhania, Charles Jekel, Abhinav Bhatele,
  and Harshitha Menon, “Optimizing Agentic Language Model Inference via
  Speculative Tool Calls,” 2025, arXiv:2512.15834.
- **Verified at:** <https://arxiv.org/abs/2512.15834>.
- **Use:** predicts tool calls within agent inference to hide tool latency.

### `sui2026paste`

- **Record:** Yifan Sui, Han Zhao, Rui Ma, Zhiyuan He, Hao Wang, Jianxun Li,
  Kaiqiang Xu, Kai Chen, and Yuqing Yang, “Parallelizing Tool Execution and LLM
  Generation for Low-Latency Agent Serving,” 2026, arXiv:2603.18897.
- **Verified at:** <https://arxiv.org/abs/2603.18897>.
- **Use:** predicts concrete future tool calls during generation and isolates
  speculative outputs until confirmation.

### `li2026specmemory`

- **Record:** Yu Li, Qinyuan Ye, Prafulla Kumar Choubey, Jiaxin Zhang, and
  Chien-Sheng Wu, “Speculate with Memory: Lossless Acceleration for LLM Agents,”
  2026, arXiv:2607.12236.
- **Verified at:** <https://arxiv.org/abs/2607.12236>.
- **Use:** augments within-trajectory speculation with transition, episodic,
  and error memory while preserving the non-speculative actor trajectory.

## Planning, reflection, and experiential agent methods

### `yao2022react`

- **Record:** Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik
  Narasimhan, and Yuan Cao, “ReAct: Synergizing Reasoning and Acting in Language
  Models,” 2022, arXiv:2210.03629.
- **Verified at:** <https://arxiv.org/abs/2210.03629>.
- **Use:** interleaves reasoning with actions against external sources or
  environments after a task is known.

### `yao2023tot`

- **Record:** Shunyu Yao, Dian Yu, Jeffrey Zhao, Izhak Shafran, Thomas L.
  Griffiths, Yuan Cao, and Karthik Narasimhan, “Tree of Thoughts: Deliberate
  Problem Solving with Large Language Models,” 2023, arXiv:2305.10601.
- **Verified at:** <https://arxiv.org/abs/2305.10601>.
- **Use:** searches and evaluates multiple reasoning paths for a presented
  problem.

### `shinn2023reflexion`

- **Record:** Noah Shinn, Federico Cassano, Edward Berman, Ashwin Gopinath,
  Karthik Narasimhan, and Shunyu Yao, “Reflexion: Language Agents with Verbal
  Reinforcement Learning,” 2023, arXiv:2303.11366.
- **Verified at:** <https://arxiv.org/abs/2303.11366>.
- **Use:** stores linguistic feedback in episodic memory to guide later trials.

### `zhao2023expel`

- **Record:** Andrew Zhao, Daniel Huang, Quentin Xu, Matthieu Lin, Yong-Jin Liu,
  and Gao Huang, “ExpeL: LLM Agents Are Experiential Learners,” 2023,
  arXiv:2308.10144.
- **Verified at:** <https://arxiv.org/abs/2308.10144>.
- **Use:** extracts reusable lessons from collections of prior trajectories.

## Test-time compute and parallel sampling

### `wang2022selfconsistency`

- **Record:** Xuezhi Wang, Jason Wei, Dale Schuurmans, Quoc V. Le, Ed H. Chi,
  Sharan Narang, Aakanksha Chowdhery, and Denny Zhou, “Self-Consistency Improves
  Chain of Thought Reasoning in Language Models,” 2022, arXiv:2203.11171.
- **Verified at:** <https://arxiv.org/abs/2203.11171>.
- **Use:** samples diverse reasoning paths for the current prompt and aggregates
  their answers.

### `snell2024testtime`

- **Record:** Charlie Snell, Jaehoon Lee, Kelvin Xu, and Aviral Kumar, “Scaling
  LLM Test-Time Compute Optimally can be More Effective than Scaling Model
  Parameters,” 2024, arXiv:2408.03314.
- **Verified at:** <https://arxiv.org/abs/2408.03314>.
- **Use:** studies adaptive allocation of inference compute after the prompt is
  available and reports dependence on prompt difficulty.

### `brown2024monkeys`

- **Record:** Bradley Brown, Jordan Juravsky, Ryan Ehrlich, Ronald Clark, Quoc V.
  Le, Christopher Ré, and Azalia Mirhoseini, “Large Language Monkeys: Scaling
  Inference Compute with Repeated Sampling,” 2024, arXiv:2407.21787.
- **Verified at:** <https://arxiv.org/abs/2407.21787>.
- **Use:** expands current-task solution coverage by repeated sampling,
  especially where candidates are automatically verifiable.

## World models and anticipatory or proactive computation

### `ha2018worldmodels`

- **Record:** David Ha and Jürgen Schmidhuber, “World Models,” 2018,
  arXiv:1803.10122.
- **Verified at:** <https://arxiv.org/abs/1803.10122>.
- **Use:** learns a compact generative environment model and trains a policy in
  imagined rollouts.

### `hafner2019dreamer`

- **Record:** Danijar Hafner, Timothy Lillicrap, Jimmy Ba, and Mohammad Norouzi,
  “Dream to Control: Learning Behaviors by Latent Imagination,” 2019,
  arXiv:1912.01603.
- **Verified at:** <https://arxiv.org/abs/1912.01603>.
- **Use:** derives behavior through imagined trajectories in a learned latent
  state space.

### `lu2024proactive`

- **Record:** Yaxi Lu, Shenzhi Yang, Cheng Qian, Guirong Chen, Qinyu Luo, Yesai
  Wu, Huadong Wang, Xin Cong, Zhong Zhang, Yankai Lin, Weiwen Liu, Yasheng Wang,
  Zhiyuan Liu, Fangming Liu, and Maosong Sun, “Proactive Agent: Shifting LLM
  Agents from Reactive Responses to Active Assistance,” 2024,
  arXiv:2410.12361.
- **Verified at:** <https://arxiv.org/abs/2410.12361>.
- **Use:** studies when an agent should initiate assistance before an explicit
  instruction.

### `hu2026proact`

- **Record:** Haoyi Hu, Qirong Lyu, Xianghan Kong, Weiwen Liu, Jianghao Lin,
  Zixuan Guo, Yan Xu, Yasheng Wang, Weinan Zhang, and Yong Yu, “Anticipate and
  Learn: Unleashing Idle-Time Compute in Proactive Agents,” 2026,
  arXiv:2605.25971.
- **Verified at:** <https://arxiv.org/abs/2605.25971>.
- **Use:** predicts likely future needs from dialogue and memory and spends
  idle-time compute gathering evidence.

## Execution-grounded and verifiable agents

### `jimenez2023swebench`

- **Record:** Carlos E. Jimenez, John Yang, Alexander Wettig, Shunyu Yao, Kexin
  Pei, Ofir Press, and Karthik Narasimhan, “SWE-bench: Can Language Models
  Resolve Real-World GitHub Issues?,” 2023, arXiv:2310.06770.
- **Verified at:** <https://arxiv.org/abs/2310.06770>.
- **Use:** evaluates repository edits against issue descriptions and executable
  software environments.

### `yang2024sweagent`

- **Record:** John Yang, Carlos E. Jimenez, Alexander Wettig, Kilian Lieret,
  Shunyu Yao, Karthik Narasimhan, and Ofir Press, “SWE-agent: Agent-Computer
  Interfaces Enable Automated Software Engineering,” 2024, arXiv:2405.15793.
- **Verified at:** <https://arxiv.org/abs/2405.15793>.
- **Use:** gives an agent a repository interface for editing files and executing
  tests and programs.

### `wang2023voyager`

- **Record:** Guanzhi Wang, Yuqi Xie, Yunfan Jiang, Ajay Mandlekar, Chaowei Xiao,
  Yuke Zhu, Linxi Fan, and Anima Anandkumar, “Voyager: An Open-Ended Embodied
  Agent with Large Language Models,” 2023, arXiv:2305.16291.
- **Verified at:** <https://arxiv.org/abs/2305.16291>.
- **Use:** stores executable skills and improves them using environment feedback,
  execution errors, and self-verification.
