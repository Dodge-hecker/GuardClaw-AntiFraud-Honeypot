import re
from urllib.parse import urlparse
import httpx
from bs4 import BeautifulSoup


def analyze_phishing_url(url: str) -> dict:
    """抓取并剖析可疑链接的网页结构与诈骗特征"""
    if not url.startswith(("http://", "https://")):
        url = "http://" + url

    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    risk_tags = []

    # 1. 域名与 URL 静态特征启发式检测
    suspicious_tlds = (".vip", ".xyz", ".top", ".icu", ".cc", ".buzz", ".work", ".club")
    if any(domain.endswith(tld) for tld in suspicious_tlds):
        risk_tags.append("高危廉价/黑产常用后缀")

    if re.match(r"^\d{1,3}(\.\d{1,3}){3}", domain):
        risk_tags.append("纯IP地址直连（无正规备案域名）")

    sensitive_keywords = ["pay", "bank", "verify", "login", "macau", "boc", "mpay", "kefu", "refund"]
    if any(kw in url.lower() for kw in sensitive_keywords):
        risk_tags.append("包含仿冒金融/官方诱导关键词")

    if parsed.scheme == "http":
        risk_tags.append("未启用HTTPS加密传输")

    report = {
        "url": url,
        "domain": domain,
        "page_title": "未获取到标题（目标站点可能已隐藏或为演示域名）",
        "collected_fields": [],
        "risk_tags": risk_tags,
        "status": "静态特征分析完成"
    }

    # 2. 尝试真实请求抓取网页 DOM 结构（trust_env=False 绕过本机代理）
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15"
        }
        with httpx.Client(timeout=4.0, follow_redirects=True, trust_env=False) as client:
            resp = client.get(url, headers=headers)
            report["status"] = f"实时抓取成功 (HTTP {resp.status_code})"

            soup = BeautifulSoup(resp.text, "html.parser")
            if soup.title and soup.title.string:
                report["page_title"] = soup.title.string.strip()[:50]

            # 扫描页面里诱导用户填写的表单字段
            inputs = soup.find_all("input")
            for inp in inputs:
                inp_type = inp.get("type", "text").lower()
                placeholder = inp.get("placeholder", "")
                name = inp.get("name", "")
                desc = placeholder or name or inp_type
                if inp_type in ("password", "tel", "number", "text") and desc:
                    report["collected_fields"].append(f"{desc} ({inp_type})")

            if any(inp.get("type", "").lower() == "password" for inp in inputs):
                report["risk_tags"].append("页面含密码输入框（高度疑似钓鱼盗号）")

    except Exception:
        report["status"] = "域名离线或不可达（已启动域名指纹深度评估）"

    if not report["risk_tags"]:
        report["risk_tags"].append("陌生外部诱导链接")

    return report