# C1 — идентичность и возможности модели

[Граница C1/C2](e2-6-r95-c-characterization-v02.md).
Основной LOCAL источник — `C1-C2/gguf-metadata.json`, template и hashes вне Git.
Проверены только header и bytes, модель в процесс не загружалась. Штатный Python
GGUF reader не доступен без numpy; metadata прочитаны однократным stdlib header
reader, без установки зависимостей. Это не проверка качества генерации.

## Идентичность и происхождение

| Поле | Наблюдение / уровень |
| --- | --- |
| Файл | LOCAL `/home/vanko/Projects/models/Qwen3-4B-Q4_K_M.gguf`, 2497280256 bytes |
| SHA-256 | LOCAL `7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5`; совпадает с HISTORICAL R941b/R945c |
| Официальный artifact | OFFICIAL HF API `Qwen/Qwen3-4B-GGUF`, revision `bc640142c66e1fdd12af0bd68f40445458f3869b`, тот же filename, size и LFS SHA-256 |
| Исходная загрузка | UNKNOWN: URL/команда/момент скачивания не восстановлены. Совпадение bytes с официальным object не восстанавливает историю получения |
| Header name | LOCAL `Qwen3 4B Instruct Awq`, finetune `Instruct-awq`; не трактовать как доказательство AWQ-квантования tensor data |
| Формат | LOCAL GGUF v3, 398 tensors; quantization_version=2, file_type=15 (Q4_K_M по llama.cpp enum) |
| Архитектура | LOCAL qwen3, dense decoder, 36 blocks, embedding 2560, FFN 9728; GQA 32 Q / 8 KV heads, head dimensions 128, rope base 1000000 |
| Контекст | LOCAL metadata 40960; это не фактический runtime n_ctx и не эмпирический quality limit |
| Tokenizer | LOCAL ggml.model=gpt2, pre=qwen2 (BPE family, не утверждение «веса GPT-2»); 151936 token entries, 151387 merges |
| Special tokens | LOCAL EOS=151645, BOS/pad=151643, add_bos_token=false; model semantics нельзя выводить только из чисел |

Официальные [GGUF files](https://huggingface.co/Qwen/Qwen3-4B-GGUF/tree/bc640142c66e1fdd12af0bd68f40445458f3869b)
и [metadata API](https://huggingface.co/api/models/Qwen/Qwen3-4B-GGUF?blobs=true)
дают content identity. Снимки API и URL/hash bindings сохранены в Evidence.
Весовой upstream revision конвертации из этого совпадения не устанавливается.
OFFICIAL model card различает native context32768 и расширение YaRN131072;
LOCAL header40960 и upstream tokenizer model_max_length131072 сами по себе
не доказывают effective runtime window или качество на этих длинах.
[Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B) — post-trained модель;
[Qwen3-4B-Base](https://huggingface.co/Qwen/Qwen3-4B-Base) — отдельный checkpoint.
Наличие обоих не делает локальную instruct-модель эквивалентом Base.

## Template и слои инструкций

LOCAL embedded Jinja SHA-256
`57f1fd00f0013a2be96aa79b857391f27e23df5b5f847072b524c897e24d0361`.
Он совпадает с HISTORICAL template hash в R945c preflight. С текущим official
[tokenizer_config](https://huggingface.co/Qwen/Qwen3-4B/blob/1cfa9a7208912126459214e8b04321603b3df60c/tokenizer_config.json)
байты **не равны**: отличаются обработка сообщений и поиск последнего user turn.
Это различие версий, не доказанный дефект или объяснение потерь completeness.

| Слой | Что установлено |
| --- | --- |
| ANIMA | System/task/read-only/source instructions и tools создаются NativeToolSession; Planner имеет собственные prompt builders. Это наблюдаемый source contract |
| Template | При tools добавляет system-блок с сигнатурами и правилами JSON tool calls; даже без user system message инструменты получают текстовую инструкцию. Tool responses заворачиваются в user/tool_response representation |
| Backend | Jinja/parser/schema machinery преобразует сообщения и ответы. Исторический argv не содержит отдельного system-prompt файла; отсутствие иных env/config overrides не аттестовано |
| Веса | Post-training может задавать предпочтения, отказы и стиль. Отсутствие общего fallback system-текста в прочитанном Jinja **не доказывает отсутствие внутренних ограничений** |

OFFICIAL Qwen объединяет thinking/non-thinking; переключение template parameter
`enable_thinking=False` локально добавляет закрытый пустой think-prefix.
Soft `/think`/`/no_think` при включённом thinking не равны hard switch.
[Technical report](https://arxiv.org/abs/2505.09388) описывает семейство и обучение;
его benchmark не является измерением локального Q4_K_M в ANIMA. Ни template, ни
специальные токены сами по себе не доказывают полноту reasoning или истинность prose.

## Открытость, веса, адаптеры и оборудование

OFFICIAL [Qwen repository](https://github.com/QwenLM/Qwen3) указывает Apache-2.0
для open weights и training frameworks. Это позволяет изменение/распространение
при соблюдении лицензии; не означает раскрытия полного training corpus,
полной воспроизводимости обучения или отсутствия safety alignment.

| Метод | Возможность / ограничения C1 |
| --- | --- |
| LoRA | Обучаются малые adapter matrices при замороженной базе; необходим совместимый checkpoint/tokenizer/target modules. llama.cpp имеет загрузку LoRA, но совместимость конкретного adapter здесь NOT_TESTED |
| QLoRA | Training pipeline с quantized base и adapters; inference GGUF Q4_K_M не тождествен NF4 training checkpoint. Нужны исходные веса/другая подготовка и совместимый стек |
| Full tuning | Изменяет базовые веса; 4B FP16 weights около 8 GB decimal уже превышают 6 GiB VRAM, без gradients/optimizer/activations. Обычное полное single-GPU обучение здесь не помещается; offload не является доказанной практичностью |

Методические первичные источники: [PEFT LoRA](https://huggingface.co/docs/peft/developer_guides/lora),
[Transformers bitsandbytes](https://huggingface.co/docs/transformers/quantization/bitsandbytes).
LOCAL GTX 1660 Ti 6144 MiB, compute capability 7.5; CPU i5-10300H, RAM
16033460224 bytes, swap 4294963200 bytes. QLoRA/LoRA feasibility зависит от
sequence length, rank, optimizer, activations и поддержки kernels: гарантий
вмещения нет, BF16 не следует предполагать для этого GPU. Inference файла 2,50 GB
не является оценкой training memory. Дообучение, установка training stack,
адаптеры и замена модели **NOT_RUN**.
