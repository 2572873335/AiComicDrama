# AI漫剧生成系统

基于 Anthropic "Effective harnesses for long-running agents" 方法论构建的全自动AI漫剧生成系统。

## 核心特性

- **Initializer Agent**: 自动初始化项目结构、功能清单、进度跟踪
- **增量工作模式**: 每次只处理一个阶段，完成后记录状态
- **完整生成流程**: 剧本 → 分镜 → 图像 → 配音 → 视频 → 后期
- **状态持久化**: 支持长时运行，可在任何阶段中断和恢复
- **多Agent协作**: 各阶段专用Agent，职责清晰

## 系统架构

```
┌─────────────────────────────────────────────┐
│           Initializer Agent                  │
│  (初始化：项目结构、功能清单、进度跟踪)       │
└─────────────────────────────────────────────┘
                      │
┌─────────────────────────────────────────────┐
│           Production Agent                   │
│  (每次执行一个未完成阶段，完成后提交状态)      │
└─────────────────────────────────────────────┘
                      │
   ┌─────────┬────────┼────────┬────────┬─────┴───┐
   ▼         ▼        ▼        ▼        ▼         ▼
┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐
│剧本  │ │分镜  │ │图像  │ │配音  │ │视频  │ │后期  │
│Agent │ │Agent │ │Agent │ │Agent │ │Agent │ │Agent │
└──────┘ └──────┘ └──────┘ └──────┘ └──────┘ └──────┘
```

## 快速开始

### 1. 初始化项目

```bash
python run.py init "青春校园恋爱故事" my_first_comic
```

这将创建项目结构并生成 `features.json` 功能清单。

### 2. 运行生成流程

```bash
python run.py run projects/my_first_comic
```

系统会自动检测当前阶段并执行对应的Agent。

### 3. 持续运行直到完成

每次运行只处理一个阶段。重复运行命令直到所有阶段完成：

```bash
# 第1次 - 剧本生成
python run.py run projects/my_first_comic

# 第2次 - 分镜设计
python run.py run projects/my_first_comic

# 第3次 - 图像生成
python run.py run projects/my_first_comic

# ...以此类推
```

### 4. 查看状态

```bash
python run.py status projects/my_first_comic
```

## 项目结构

每个项目包含以下目录和文件：

```
projects/my_first_comic/
├── features.json          # 功能清单和进度跟踪（核心文件）
├── progress.json          # 进度历史记录
├── init.sh / init.bat     # 初始化脚本
├── README.md              # 项目说明
├── scripts/               # 剧本文件
│   ├── script.json        # 剧本数据结构
│   ├── characters.json    # 角色设定
│   └── script.txt         # 人类可读剧本
├── storyboards/           # 分镜文件
│   ├── storyboard.json    # 分镜数据
│   └── visual_preview.md  # 可视预览
├── images/                # 生成的图像
│   ├── scene_*.png        # 场景图像
│   └── manifest.json      # 图像清单
├── audio/                 # 配音音频
│   ├── narration_*.mp3    # 旁白音频
│   ├── dialogue_*.mp3     # 对话音频
│   └── manifest.json      # 音频清单
├── video/                 # 视频文件
│   ├── draft.mp4          # 视频草稿
│   ├── timeline.json      # 时间线配置
│   └── edit_script.py     # 视频编辑脚本
└── output/                # 最终输出
    ├── final.mp4          # 最终视频
    ├── subtitles.srt      # 字幕文件
    └── post_process.py    # 后期处理脚本
```

## 核心方法论（基于Anthropic研究）

### 1. Initializer Agent模式

第一个会话使用专门的prompt初始化环境：

- 创建详细的 `features.json` 功能清单
- 设置项目目录结构
- 生成 `init.sh` 初始化脚本
- 创建初始进度记录

### 2. 增量工作模式

每个后续会话：

1. 读取 `features.json` 了解当前进度
2. 读取 `progress.json` 了解历史记录
3. **只执行一个未完成的功能**
4. 完成后更新 `features.json` 状态
5. 记录进度到 `progress.json`

### 3. 清洁状态原则

每个阶段结束后：

- 生成完整的状态文档
- 创建下一阶段的输入文件
- 不遗留"半成品"状态

## 各阶段Agent说明

### 剧本Agent (ScriptAgent)

- **输入**: 漫剧主题
- **输出**: `scripts/script.json`, `characters.json`, `script.txt`
- **功能**: 生成完整剧本，包括场景、对话、角色设定

### 分镜Agent (StoryboardAgent)

- **输入**: `scripts/script.json`
- **输出**: `storyboards/storyboard.json`, `visual_preview.md`
- **功能**: 将剧本转换为分镜，生成图像提示词

### 图像Agent (ImageAgent)

- **输入**: `storyboards/storyboard.json`
- **输出**: `images/*.png`, `images/manifest.json`
- **功能**: 根据分镜生成场景图像（需要接入图像生成API）

### 配音Agent (VoiceAgent)

- **输入**: `scripts/script.json`
- **输出**: `audio/*.mp3`, `audio/manifest.json`
- **功能**: 生成旁白和角色对话音频（需要接入TTS API）

### 视频Agent (VideoAgent)

- **输入**: `images/manifest.json`, `audio/manifest.json`
- **输出**: `video/draft.mp4`, `video/timeline.json`, `edit_script.py`
- **功能**: 创建时间线，生成视频编辑脚本

### 后期Agent (PostProcessAgent)

- **输入**: `video/timeline.json`, `scripts/script.json`
- **输出**: `output/final.mp4`, `subtitles.srt`, `post_process.py`
- **功能**: 添加字幕、生成后期处理脚本

## 生产环境部署

当前版本为演示框架，生产部署需要：

### 1. 接入图像生成API

修改 `agents/image_agent.py` 中的 `_generate_image` 方法：

```python
# 接入Midjourney/DALL-E 3/Stable Diffusion等
response = image_api.generate(prompt=shot["image_prompt"])
image_data = response.download()
with open(image_path, 'wb') as f:
    f.write(image_data)
```

### 2. 接入语音合成API

修改 `agents/voice_agent.py` 中的 `_generate_narration` 和 `_generate_dialogue` 方法：

```python
# 接入Azure TTS/ElevenLabs等
audio_data = tts_api.synthesize(text=text, voice=voice_id)
with open(audio_path, 'wb') as f:
    f.write(audio_data)
```

### 3. 视频合成

安装MoviePy并运行生成的脚本：

```bash
pip install moviepy
python video/edit_script.py
python output/post_process.py
```

## 工作原理

### 状态管理

系统通过 `features.json` 跟踪所有阶段状态：

```json
{
  "project_info": {
    "name": "my_first_comic",
    "theme": "青春校园恋爱故事",
    "status": "in_progress"
  },
  "stages": [
    {
      "id": "script",
      "name": "剧本生成",
      "status": "completed",
      "order": 1
    },
    {
      "id": "storyboard",
      "name": "分镜设计",
      "status": "in_progress",
      "order": 2
    }
    // ...
  ]
}
```

### 增量执行

每次运行 `run.py`：

1. 读取 `features.json` 获取当前阶段
2. 执行对应Agent
3. Agent完成工作后更新状态
4. 下次运行时自动进入下一阶段

这种设计允许：
- 在长时任务中安全中断
- 从失败点恢复
- 逐步审查和调优每个阶段

## 配置

修改 `config/settings.py` 调整系统参数：

```python
SCRIPT_CONFIG = {
    "min_scenes": 5,
    "max_scenes": 15,
    "min_characters": 2,
    "max_characters": 6
}

IMAGE_CONFIG = {
    "width": 1920,
    "height": 1080,
    "format": "png"
}
```

## 故障排除

### 项目初始化失败

检查是否有写权限：
```bash
ls -la projects/
```

### 某个阶段失败

查看详细错误信息：
```bash
python run.py status <项目路径>
cat <项目路径>/progress.json
```

### 图像/音频未生成

当前版本使用占位文件。生产环境需要接入相应的API。

## 技术栈

- **Python 3.8+**
- **标准库**: json, os, datetime, typing
- **视频处理**: MoviePy (可选)
- **图像生成**: Midjourney API / DALL-E 3 / Stable Diffusion (需接入)
- **语音合成**: Azure TTS / ElevenLabs (需接入)

## 许可证

MIT License

## 致谢

基于 Anthropic 的 "Effective harnesses for long-running agents" 研究构建。

参考: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
