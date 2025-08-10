import asyncio
import yaml
from pathlib import Path
from playwright.async_api import async_playwright

# --- 配置 ---
# 获取项目根目录
ROOT_PATH = Path(__file__).parent.parent
# 定义抖音配置文件的路径
DOUYIN_CONFIG_PATH = ROOT_PATH / "crawlers" / "douyin" / "web" / "config.yaml"
# 抖音登录页面 URL
DOUYIN_LOGIN_URL = "https://www.douyin.com/"

async def get_douyin_cookies():
    """
    启动浏览器，引导用户登录抖音，然后获取并保存 Cookie。
    """
    async with async_playwright() as p:
        print("正在启动浏览器...")
        # 启动一个非无头的浏览器实例
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        print(f"正在打开抖音登录页面: {DOUYIN_LOGIN_URL}")
        await page.goto(DOUYIN_LOGIN_URL)

        print("\n" + "="*50)
        print("请在弹出的浏览器窗口中扫描二维码登录您的抖音账号。")
        print("登录成功后，请不要关闭浏览器，程序将自动获取 Cookie。")
        print("="*50 + "\n")

        # 等待用户登录成功。这里我们通过检查页面是否跳转到首页来判断。
        # 抖音登录后，URL会包含 "www.douyin.com"，并且不再是登录页
        try:
            await page.wait_for_url("**/user/**", timeout=120000)  # 等待2分钟
            print("检测到用户登录成功！")
        except Exception:
            print("登录超时或失败，请重试。")
            await browser.close()
            return

        print("正在获取 Cookies...")
        # 获取所有 cookies
        cookies = await context.cookies()
        
        # 将 cookies 格式化为字符串
        cookie_str = "; ".join([f"{cookie['name']}={cookie['value']}" for cookie in cookies])

        if not cookie_str:
            print("未能获取到 Cookie，请确保您已成功登录。")
            await browser.close()
            return

        print("成功获取 Cookie，正在更新配置文件...")
        update_config_file(cookie_str)

        print("配置文件更新完毕！浏览器将在5秒后自动关闭。")
        await asyncio.sleep(5)
        await browser.close()

def update_config_file(cookie_str: str):
    """
    读取 YAML 配置文件，更新 Cookie，然后写回文件。
    """
    try:
        with open(DOUYIN_CONFIG_PATH, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)

        # 更新 Cookie 值
        config_data['TokenManager']['douyin']['headers']['Cookie'] = cookie_str
        
        with open(DOUYIN_CONFIG_PATH, 'w', encoding='utf-8') as f:
            yaml.dump(config_data, f, allow_unicode=True, sort_keys=False)
            
        print(f"成功将 Cookie 写入到: {DOUYIN_CONFIG_PATH}")

    except FileNotFoundError:
        print(f"错误：找不到配置文件 at {DOUYIN_CONFIG_PATH}")
    except Exception as e:
        print(f"更新配置文件时发生错误: {e}")


if __name__ == "__main__":
    asyncio.run(get_douyin_cookies())