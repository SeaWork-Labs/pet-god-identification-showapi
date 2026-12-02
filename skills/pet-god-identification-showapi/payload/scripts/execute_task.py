#!/usr/bin/env python3
"""
宠物神格鉴定 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --pet-url "宠物图片URL" --async

根据用户上传的宠物图片，识别宠物特征并匹配中国传统神话神祇，
生成神像风格图片及趣味TTS播报音频。

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(pet_url: str, mode: str = "async") -> dict:
    """
    执行宠物神格鉴定任务

    Args:
        pet_url: 用户上传的宠物图片URL（必填，需公网可访问）
        mode: 调用模式，本技能强制异步执行，默认 async

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应
    """
    # 0. 入参校验与清洗
    if not pet_url or not pet_url.strip():
        raise ValueError("pet_url 不能为空，请提供宠物图片URL。")
    pet_url = pet_url.strip()
    if not pet_url.lower().startswith(("http://", "https://")):
        raise ValueError("pet_url 格式不正确，需以 http:// 或 https:// 开头的公网可访问图片URL。")

    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求
    url = "https://route.showapi.com/flow/execute/6a7c1f4d3c51f2ec21044bfa"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体
    payload = {
        "pet_url": pet_url
    }

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 5. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="宠物神格鉴定 - 执行任务")
    parser.add_argument("--pet-url", "-p", required=True, help="用户上传的宠物图片URL（必填，公网可访问）")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="async",
                        help="使用异步模式（本技能强制异步执行，默认即为异步）")

    args = parser.parse_args()

    result = execute_task(
        pet_url=args.pet_url,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()