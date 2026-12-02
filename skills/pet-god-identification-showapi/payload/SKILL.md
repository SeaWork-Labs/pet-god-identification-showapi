---
name: pet-god-identification-showapi
description: 根据宠物图片识别种类、毛色、体型、气质特征，自动匹配最契合的中国传统神话神祇，生成神像风格图片及TTS仪式感播报音频；适用于宠物趣味鉴定、神话风宠物写真、社交媒体萌宠内容创作、人宠互动娱乐场景
dependency:
  python: []
---

# 宠物神格鉴定

## 任务目标
- 上传一张宠物图片，自动鉴定其最契合的中国传统神话神祇（如财神、灶神、门神、月老、龙王、哪吒等）
- 具备宠物特征识别、神格匹配、神像图片生成、TTS语音播报能力
- 触发场景：宠物趣味娱乐、神话风格写真创作、社交媒体萌宠内容制作、人宠互动玩法

## 能力组成

### 能力流程描述
该技能由 7 个步骤组成，形成「合规校验 → 特征识别与神格匹配 → 提示词优化 → 图片/语音双线并行生成 → 结果汇总」的完整链路：

1. **合规校验优化**（step_0）：对用户输入的宠物图片URL及请求内容进行合规校验与优化，保障内容安全合法。
2. **宠物神格视觉识别与解析**（step_1）：识别图中宠物的种类、毛色、体型和气质特征，据此匹配一个最契合的中国传统神话神祇，输出神格名称、司掌领域、匹配理由，以及将宠物化身该神祇的视觉描述（服饰、法器、光环等）与TTS播报文案，所有描述使用简体中文。
3. **神像图生图提示词专业优化**（step_2）：接收 step_1 输出的神格名称（god_name）与基础图像提示词（base_image_prompt），对图生图提示词进行专业化增强，提升神像出图的细节与质感。
4. **启动神像图片生成任务**（step_3）：以优化后的提示词、1:1 画幅、用户原始宠物图作为参考图，发起图生图任务。
5. **轮询神像图片生成状态**（step_4）：以 5 秒间隔轮询图片生成状态（超时上限 1200 秒），直至任务成功并取得神像图片URL。
6. **启动TTS语音播报任务**（step_5）：使用 glm-tts 模型、tongtong 音色，将 step_1 输出的仪式感播报文案（tts_text）转换为语音，与图片生成链路并行执行。
7. **轮询TTS语音生成状态**（step_6）：以 5 秒间隔轮询语音生成状态（超时上限 1200 秒），直至任务成功并取得播报音频URL。

**数据流转**：step_1 的识别结果分别流向 step_2（提示词优化）与 step_5（TTS转换）两条支路；step_2 的增强提示词流向 step_3（图片生成）；图片链路（step_3→step_4）与语音链路（step_5→step_6）并行推进，最终与神格鉴定信息（god_name、god_domain、match_reason、tts_text）汇总为 6 个输出字段。

**人机协作节点**：用户仅需提供一张宠物图片URL；轮询等待由系统自动完成，Agent 需在每轮轮询后将已获得的核心信息即时同步反馈给用户，直至完整结果产出。

### 技能能力组成流程图
官方流程图：

![技能能力组成流程图](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a7c1f4d3c51f2ec21044bfa/snapshot/flow_chart/c5b96b3450.jpg?t=1786520633)

```mermaid
flowchart TD
    A["用户输入: 宠物图片URL"] --> B["step_0 合规校验优化"]
    B --> C["step_1 宠物神格视觉识别与解析"]
    C --> D["step_2 神像图生图提示词专业优化"]
    C --> E["step_5 启动TTS语音播报任务"]
    D --> F["step_3 启动神像图片生成任务"]
    F --> G["step_4 轮询神像图片生成状态"]
    E --> H["step_6 轮询TTS语音生成状态"]
    G --> I["输出: god_image_url 神像图片"]
    H --> J["输出: tts_audio_url 播报音频"]
    C --> K["输出: god_name / god_domain / match_reason / tts_text"]
    I --> L["最终结果汇总输出"]
    J --> L
    K --> L
```

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a7c1f4d3c51f2ec21044bfa"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现神像图片，并嵌入TTS播报音频播放控件。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   获取用户上传的宠物图片URL（必填，需公网可访问），建议图片清晰、宠物主体完整、光线充足。

2. **异步提交生成任务**
   调用脚本异步执行神格鉴定、神像图片与TTS语音生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --pet-url "https://showapi-pub-hangzhou.oss-cn-hangzhou.aliyuncs.com/huangye/img_df541624-8978-4eb4-9894-2cf3b3a4077e.jpg" --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**（如已识别出的神格名称、匹配理由、文案等），直至获取完整结果（god_image_url 与 tts_audio_url 均已生成）。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```
4. 等待结果完成
  必须轮询直到完成。

5. **结果解析与落地应用**
   提取神格名称、司掌领域、匹配理由、播报文案，以及神像图片URL、播报音频URL，用于后续展示或内容创作。

6. 生成html页面
   生成一个简单的html页面来融合返回的主要信息，特别是神像图片，同时嵌入TTS播报音频播放控件与神格鉴定文案。

## 使用示例
### 示例1：宠物趣味鉴定
- 输入：一张宠物照片URL（如金毛犬、橘猫等）
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：匹配的神话神祇名称+司掌领域+匹配理由+神像风格图片+仪式感播报音频
- 配置要点：确保图片URL公网可访问，宠物主体清晰完整

### 示例2：社交媒体萌宠内容创作
- 输入：为萌宠账号制作「宠物封神」系列神话风内容
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：神像风格图片+TTS播报音频，可直接用于短视频、图文帖发布
- 配置要点：可结合神格名称与播报文案打造系列化人设内容

### 示例3：神话风宠物写真/头像制作
- 输入：宠物正面特写照片URL
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：1:1 神像风格头像图，含服饰、法器、光环等神格视觉元素
- 配置要点：优先使用宠物正面清晰特写，出图还原度更高

## 生成效果示例
### 描述
技能运行完成后输出 6 个核心字段：神格名称、司掌领域、匹配理由、TTS播报文案、神像图片URL、播报音频URL。神像图片为 1:1 画幅的中国传统神话风格形象，融合宠物本身的毛色、体型、气质特征，并呈现服饰、法器、光环等神格视觉元素；播报音频为 tongtong 音色的中文仪式感播报，适合配图播放。建议以 HTML 页面融合展示图片、音频与神格鉴定信息。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

![生成效果示例1](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a7c1f4d3c51f2ec21044bfa/snapshot/caseImgs/d1e7d7453e.png?t=1786520544)

![生成效果示例2](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a7c1f4d3c51f2ec21044bfa/snapshot/caseImgs/ff63b994c5.png?t=1786520545)

![生成效果示例3](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a7c1f4d3c51f2ec21044bfa/snapshot/caseImgs/66aac6d47c.png?t=1786520546)

接口返回 JSON 示例（任务查询最终轮）：
```json
{
  "showapi_res_body": {
    "god_name": "财神",
    "god_domain": "司掌天下财源、福禄与祥瑞之气",
    "match_reason": "该宠物毛色金黄油亮，体态圆润敦实，面相憨态可掬且自带富足喜庆气质，与民间信仰中财神的祥瑞富态形象高度契合，故匹配为财神。",
    "tts_text": "恭迎财神驾到！观尔毛色金黄、体态丰润，憨态之中自带聚财纳福的贵气。今日敕封尔为「招财进宝天尊」，司掌一家财运与福气。愿尔镇宅纳福、招财进宝，岁岁平安、年年有余！",
    "god_image_url": "https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a7c1f4d3c51f2ec21044bfa/snapshot/caseImgs/d1e7d7453e.png",
    "tts_audio_url": "https://example.com/audio/god_tts_tongtong.mp3"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```
> 注：以上 JSON 为示例数据，实际字段内容以真实调用返回为准。

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交宠物神格鉴定任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "god_name": "匹配的神话神祇名称",
    "god_domain": "神格司掌领域",
    "match_reason": "神格匹配理由",
    "tts_text": "TTS播报仪式感文案",
    "god_image_url": "生成的神像风格图片URL",
    "tts_audio_url": "生成的TTS播报音频URL"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 3. 输出字段说明
| 字段 | 类型 | 说明 |
| --- | --- | --- |
| god_name | string | 匹配的中国传统神话神祇名称 |
| god_domain | string | 该神祇司掌的领域 |
| match_reason | string | 宠物特征与神格匹配的逻辑解释 |
| tts_text | string | TTS语音播报的仪式感文案内容 |
| god_image_url | string(url) | 生成的神像风格图片访问地址 |
| tts_audio_url | string(url) | 生成的TTS语音播报音频访问地址 |

## 注意事项
1. pet_url 为必填项，需为公网可访问的图片URL，建议图片清晰、宠物主体完整。
2. 所有任务**强制异步执行**，不支持同步模式。
3. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
4. 图片生成与语音生成双线并行，整体耗时较长（各链路轮询超时上限 1200 秒），请耐心等待轮询完成。
5. 神格匹配结果基于宠物视觉特征识别生成，仅供娱乐参考。
6. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。