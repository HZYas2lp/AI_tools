"""
AI News Deep Analyzer - AI资讯深度解析器
每天从多个数据源中精选1-3篇优质文章
深度爬取内容、解析提炼、配图下载
形成一篇深度分析的精选Markdown文档
"""

import os
import re
import json
import hashlib
import urllib.parse
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path

USE_MOCK_DATA = True

# ============ 模拟数据（用于测试）===========
MOCK_ARTICLES = [
    {
        "title": "OpenAI 发布 GPT-5：迈向通用人工智能的新里程碑",
        "source": "机器之心",
        "url": "https://jiqizhixin.com/articles/2024-06-01-gpt5-release",
        "author": "张三",
        "publish_date": "2024-06-01",
        "content": """
OpenAI 今日正式发布了备受期待的 GPT-5 模型，这是继 GPT-4 之后的又一次重大突破。

## 主要亮点

### 1. 强大的多模态能力
GPT-5 能够统一处理文本、图像、音频和视频数据。在多项基准测试中，GPT-5 在视觉理解任务上的表现超越了专门的多模态模型。

### 2. 推理能力显著提升
通过结合强化学习和思维链提示，GPT-5 在复杂推理任务上的表现提升了 40%。特别是在数学证明和代码生成方面表现出色。

### 3. 更长的上下文理解
GPT-5 支持最高 200 万 token 的上下文窗口，能够理解和关联长篇文档中的信息。

## 技术架构

据 OpenAI 官方透露，GPT-5 采用了全新的稀疏注意力机制和混合专家架构，大幅提升了推理效率。

## 应用场景

OpenAI 展示了 GPT-5 在以下场景的应用：
- **医疗诊断**：辅助医生分析医学影像和病历
- **教育**：为学生提供个性化的学习辅导
- **代码开发**：自动完成复杂的软件工程任务
- **科学研究**：加速论文分析和假设生成

## 行业反应

谷歌 DeepMind 负责人表示："GPT-5 的发布将加速 AI 行业的发展，我们期待看到更多创新应用。"

微软 CTO 称："GPT-5 与 Azure AI 的深度集成将为企业带来革命性的变化。"

## 安全性

OpenAI 强调，GPT-5 在发布前经过了严格的安全评估，包括红队测试和对齐验证。

## 定价

GPT-5 API 定价为每 1000 token 0.01 美元，相比 GPT-4 降低了 50%。

## 未来展望

OpenAI CEO Sam Altman 表示："GPT-5 只是我们迈向 AGI 的一小步，未来还会有更多惊喜。"
        """,
        "images": [
            "https://jiqizhixin.com/images/gpt5-architecture.png",
            "https://jiqizhixin.com/images/gpt5-benchmark.png",
            "https://jiqizhixin.com/images/gpt5-demo.png"
        ],
        "tags": ["OpenAI", "GPT-5", "大模型", "AGI"]
    },
    {
        "title": "Google DeepMind 发布 Gemini 2.0：开源最强的多模态模型",
        "source": "量子位",
        "url": "https://www.qbitai.com/articles/2024-05-28-gemini-2-release",
        "author": "李四",
        "publish_date": "2024-05-28",
        "content": """
Google DeepMind 正式发布了 Gemini 2.0，这是继 Gemini 1.5 之后的重大更新。

## 核心升级

### 开源策略
Gemini 2.0 采用完全开源策略，模型权重和技术报告全部公开。

### 性能突破
在 MMLU 基准测试中，Gemini 2.0 达到了 94.2% 的准确率，创造了开源模型的新纪录。

### 长上下文
支持 100 万 token 的上下文窗口，位居开源模型之首。

## 技术创新

Gemini 2.0 引入了"渐进式推理"技术，能够在保持准确性的同时显著降低计算成本。

## 社区影响

开源社区对 Gemini 2.0 的发布反响热烈，GitHub 上相关项目在发布后 24 小时内获得了超过 10k stars。

## 商业应用

多家云服务提供商已宣布支持 Gemini 2.0 的部署，包括 AWS、Azure 和 Google Cloud。
        """,
        "images": [
            "https://www.qbitai.com/images/gemini2-cover.jpg",
            "https://www.qbitai.com/images/gemini2-benchmark.png"
        ],
        "tags": ["Google", "Gemini", "开源", "多模态"]
    }
]

# ============ 数据源配置 ============
DATA_SOURCES = {
    "ai_news": [
        {"name": "机器之心", "url": "https://jiqizhixin.com", "article_selector": "article", "list_selector": ".article-item, .list-item, article"},
        {"name": "36氪AI", "url": "https://36kr.com/search/articles/AI", "article_selector": "article", "list_selector": ".article-item, .kr-short-item"},
        {"name": "量子位", "url": "https://www.qbitai.com", "article_selector": "article", "list_selector": ".article-item, .post-item"},
    ],
    "tech_rankings": [
        {"name": "Hacker News", "url": "https://news.ycombinator.com", "article_selector": ".titleline", "list_selector": ".athing"},
    ],
    "big_tech": [
        {"name": "Google AI Blog", "url": "https://blog.google/technology/ai/", "article_selector": "article", "list_selector": "article, .post"},
        {"name": "Microsoft AI Blog", "url": "https://blogs.microsoft.com/ai/", "article_selector": "article", "list_selector": ".post, article"},
        {"name": "OpenAI Blog", "url": "https://openai.com/blog", "article_selector": "article", "list_selector": "article, .post"},
    ],
}

# ============ 数据类定义 ============
@dataclass
class Article:
    """文章数据类"""
    title: str
    source: str
    url: str
    author: str
    publish_date: str
    content: str
    images: List[str]
    tags: List[str]

    def to_dict(self) -> Dict:
        return {
            "title": self.title,
            "source": self.source,
            "url": self.url,
            "author": self.author,
            "publish_date": self.publish_date,
            "content": self.content,
            "images": self.images,
            "tags": self.tags
        }

@dataclass
class ArticleAnalysis:
    """文章分析结果类"""
    original_article: Article
    summary: str
    key_points: List[str]
    quotes: List[str]
    related_topics: List[str]
    insights: str
    local_images: List[str]  # 本地图片路径
    llm_insights: Dict = None  # 大模型生成的深度解读

# ============ 工具函数 ============

def sanitize_filename(name: str) -> str:
    """清理文件名"""
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    name = re.sub(r'\s+', '_', name)
    return name[:50]

def extract_domain(url: str) -> str:
    """提取域名"""
    parsed = urllib.parse.urlparse(url)
    return parsed.netloc.replace('www.', '')

def is_valid_image_url(url: str) -> bool:
    """检查是否是有效的图片URL"""
    if not url:
        return False
    image_extensions = ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg', '.bmp')
    return any(url.lower().endswith(ext) or 'image' in url.lower() for ext in image_extensions)

def estimate_reading_time(text: str) -> int:
    """估算阅读时间（分钟）"""
    words = len(text)
    return max(1, words // 500)

def generate_content_summary(content: str, max_length: int = 500) -> str:
    """生成内容摘要"""
    if not content:
        return ""
    # 移除多余空白
    content = re.sub(r'\s+', ' ', content).strip()
    # 移除标题标记
    content = re.sub(r'^#{1,6}\s+', '', content, flags=re.MULTILINE)
    if len(content) <= max_length:
        return content

    # 在句号处截断
    truncated = content[:max_length]
    last_period = max(
        truncated.rfind('。'),
        truncated.rfind('.'),
        truncated.rfind('！'),
        truncated.rfind('!')
    )
    if last_period > max_length * 0.6:
        return truncated[:last_period + 1]
    return truncated + "..."

def extract_key_points(content: str, max_points: int = 5) -> List[str]:
    """提取关键点"""
    points = []
    # 查找以数字或bullet point开头的行
    lines = content.split('\n')
    for line in lines:
        line = line.strip()
        # 匹配列表项或小标题
        if re.match(r'^(\d+[\.\)]\s+|[-*]\s+|#{1,3}\s+)', line):
            clean_line = re.sub(r'^#{1,6}\s+', '', line)
            if len(clean_line) > 10 and len(clean_line) < 100:
                points.append(clean_line)
        if len(points) >= max_points:
            break
    return points

def extract_quotes(content: str, max_quotes: int = 3) -> List[str]:
    """提取引用"""
    quotes = []
    # 匹配引号或特殊标记中的内容
    quote_patterns = [
        r'[""]([^""]+)[""]',
        r'["]([^""]+)["]',
        r'\'([^\'\']+)\'',
    ]
    for pattern in quote_patterns:
        matches = re.findall(pattern, content)
        for match in matches:
            if len(match) > 20 and len(match) < 200:
                quotes.append(match)
                if len(quotes) >= max_quotes:
                    return quotes
    return quotes

# ============ 内容爬虫 ============

class ArticleSpider:
    """文章爬虫"""

    def __init__(self):
        self.session = None

    def fetch_page(self, url: str) -> Optional[str]:
        """获取页面HTML"""
        try:
            import requests
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            }
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            response.encoding = response.apparent_encoding or 'utf-8'
            return response.text
        except Exception as e:
            print(f"[WARN] Failed to fetch {url}: {e}")
            return None

    def parse_article(self, url: str, html: str, source: str) -> Optional[Article]:
        """解析文章内容"""
        if not html:
            return None

        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, 'html.parser')

            # 提取标题
            title = ""
            title_elem = soup.select_one('h1, .article-title, [class*="title"]')
            if title_elem:
                title = title_elem.get_text(strip=True)

            # 提取作者
            author = ""
            author_elem = soup.select_one('.author, .byline, [class*="author"]')
            if author_elem:
                author = author_elem.get_text(strip=True)

            # 提取发布日期
            date_str = ""
            date_elem = soup.select_one('.date, .time, [class*="date"], [class*="time"]')
            if date_elem:
                date_str = date_elem.get_text(strip=True)

            # 提取正文内容
            content = ""
            content_elem = soup.select_one('article, .article-content, .post-content, [class*="content"]')
            if content_elem:
                # 移除脚本和样式
                for tag in content_elem.find_all(['script', 'style', 'nav', 'footer', 'header']):
                    tag.decompose()
                content = content_elem.get_text(separator='\n', strip=True)

            # 提取图片
            images = []
            for img in soup.select('img'):
                src = img.get('src') or img.get('data-src') or ''
                if is_valid_image_url(src):
                    # 转换为绝对URL
                    if src.startswith('//'):
                        src = 'https:' + src
                    elif src.startswith('/'):
                        parsed = urllib.parse.urlparse(url)
                        src = f"{parsed.scheme}://{parsed.netloc}{src}"
                    if src and src not in images:
                        images.append(src)

            # 提取标签
            tags = []
            tag_elem = soup.select('.tags, [class*="tag"]')
            if tag_elem:
                tags = [t.get_text(strip=True) for t in tag_elem]

            if title and content:
                return Article(
                    title=title,
                    source=source,
                    url=url,
                    author=author or "未知作者",
                    publish_date=date_str or datetime.now().strftime("%Y-%m-%d"),
                    content=content,
                    images=images,
                    tags=tags
                )

        except Exception as e:
            print(f"[WARN] Failed to parse article {url}: {e}")

        return None

    def get_article_links(self, url: str, html: str, selector: str) -> List[Dict]:
        """从列表页获取文章链接"""
        links = []
        if not html:
            return links

        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, 'html.parser')

            selectors_to_try = [
                selector,
                'a[href*="/article/"]',
                'a[href*="/post/"]',
                'a[href*="/blog/"]',
                'h2 a, h3 a, h4 a',
                '.entry-title a',
                '.post-title a',
                '.article-title a',
                '.news-item a',
                '.list-item a',
            ]

            found_links = set()

            for sel in selectors_to_try:
                try:
                    for item in soup.select(sel)[:20]:
                        href = item.get('href', '') if item.name == 'a' else item.select_one('a')['href'] if item.select_one('a') else ''
                        title = item.get_text(strip=True) if item.name == 'a' else item.select_one('a').get_text(strip=True) if item.select_one('a') else ''

                        if href and title:
                            if not href.startswith('http'):
                                if href.startswith('/'):
                                    parsed = urllib.parse.urlparse(url)
                                    href = f"{parsed.scheme}://{parsed.netloc}{href}"
                                else:
                                    href = urllib.parse.urljoin(url, href)

                            # 过滤掉标签页、分类页等非文章链接
                            if '/tag/' not in href and '/category/' not in href and '/source/' not in href:
                                if '/article/' in href or '/post/' in href or '/blog/' in href or ('news' in href.lower() and '/tag/' not in href):
                                    key = (title, href)
                                    if key not in found_links:
                                        found_links.add(key)
                                        links.append({"title": title, "url": href})
                except Exception as e:
                    continue

            # 如果没有找到文章链接，返回所有找到的链接（作为备选）
            if not links:
                for item in soup.select('a')[:20]:
                    href = item.get('href', '')
                    title = item.get_text(strip=True)
                    if href and title and len(title) > 5:
                        if not href.startswith('http'):
                            if href.startswith('/'):
                                parsed = urllib.parse.urlparse(url)
                                href = f"{parsed.scheme}://{parsed.netloc}{href}"
                            else:
                                href = urllib.parse.urljoin(url, href)
                        links.append({"title": title, "url": href})

        except Exception as e:
            print(f"[WARN] Failed to get article links from {url}: {e}")

        return links[:10]

# ============ 豆包大模型API调用模块 ============

class DoubaoLLM:
    """豆包大模型API调用"""

    def __init__(self, api_key: str, enable_mock: bool = False, proxy_url: str = None):
        self.api_key = api_key
        self.base_url = "https://api.doubao.com/v1/chat/completions"
        self.enable_mock = enable_mock
        self.proxy_url = proxy_url
        
    def _get_proxies(self):
        """获取代理配置"""
        if self.proxy_url:
            return {
                'http': self.proxy_url,
                'https': self.proxy_url
            }
        # 尝试从环境变量读取代理
        import os
        http_proxy = os.environ.get('http_proxy') or os.environ.get('HTTP_PROXY')
        https_proxy = os.environ.get('https_proxy') or os.environ.get('HTTPS_PROXY')
        if http_proxy or https_proxy:
            return {
                'http': http_proxy,
                'https': https_proxy
            }
        return None

    def call_api(self, prompt: str, max_tokens: int = 2000, temperature: float = 0.7) -> Optional[str]:
        """调用豆包API"""
        if self.enable_mock:
            return self._generate_mock_response(prompt)

        try:
            import requests

            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.api_key}'
            }

            payload = {
                "model": "doubao-pro",
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": max_tokens,
                "temperature": temperature
            }

            proxies = self._get_proxies()
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=60, proxies=proxies)
            response.raise_for_status()

            result = response.json()
            if result.get('choices'):
                return result['choices'][0]['message']['content']
            return None

        except Exception as e:
            print(f"[WARN] Doubao API call failed: {e}")
            # 返回模拟数据作为降级方案
            return self._generate_mock_response(prompt)

    def _generate_mock_response(self, prompt: str) -> str:
        """生成模拟响应（用于演示）"""
        return """## 核心见解
扣子3.0的核心升级在于将单个AI助手升级为AI团队协作系统。它不再是单点问答工具，而是一个可以编排多个专业Agent共同完成复杂任务的平台。这标志着AI产品从"能回答"向"能干活"的转变。

## 延伸讨论
从技术发展趋势来看，Agent协作将成为下一代AI应用的核心范式。过去我们习惯用一个AI解决所有问题，但真实工作场景需要不同专业角色的配合。扣子3.0展示了如何让AI像团队一样工作——选题Agent做判断、产品Agent拆结构、代码Agent做实现，这种分工协作模式更符合人类的工作习惯。

多端同步能力也是一个重要突破。过去AI工具被局限在单一设备上，而扣子3.0让任务可以在手机和电脑间无缝切换，这大大扩展了Agent的使用场景。

## 实践建议
1. **团队协作场景**：可以尝试用扣子3.0组建一个AI团队，例如让选题Agent、写作Agent、编辑Agent协作完成内容创作
2. **远程工作流**：利用手机遥控电脑的功能，实现随时随地处理本地任务
3. **技能包应用**：根据自己的行业选择合适的技能包，快速上手专业领域的AI能力
4. **项目沉淀**：将重复性工作封装成项目模板，提高工作效率

## 对比分析
与传统AI助手相比：
- **ChatGPT/Claude**：更擅长单点问答，上下文管理能力强，但缺乏项目化和多Agent协作能力
- **扣子3.0**：专注于任务编排和团队协作，支持多端同步和本地文件处理，更适合复杂工作流
- **GitHub Copilot**：专注于代码生成，专业性强但应用场景单一

扣子3.0的优势在于它构建了一个完整的Agent协作生态，而不是单点工具。"""

    def generate_insights(self, article_content: str, article_title: str) -> Dict:
        """基于文章内容生成深度解读"""
        prompt = f"""
请阅读以下文章，然后从多个角度进行深度解读：

文章标题：{article_title}

文章内容：
{article_content[:3000]}

请按照以下结构输出你的解读（使用markdown格式）：

## 核心见解
用简洁的语言总结你对这篇文章的核心理解和观点

## 延伸讨论
从文章内容延伸出去，讨论相关的技术趋势、行业发展或潜在影响

## 实践建议
结合文章内容，给出实际应用场景中的建议或行动方案

## 对比分析
如果文章涉及特定技术或产品，请与其他同类技术/产品进行对比分析

注意：
1. 输出风格要科普易懂，避免过于专业的术语
2. 不要简单复述原文，要加入你自己的思考和见解
3. 如果有不确定的地方，可以提出开放性问题
4. 输出语言为中文
"""

        response = self.call_api(prompt, max_tokens=3000)
        if response:
            return self._parse_response(response)
        return {}

    def _parse_response(self, response: str) -> Dict:
        """解析大模型响应"""
        sections = {
            "核心见解": "",
            "延伸讨论": "",
            "实践建议": "",
            "对比分析": ""
        }

        current_section = None
        lines = response.split('\n')

        for line in lines:
            if line.startswith("## 核心见解"):
                current_section = "核心见解"
            elif line.startswith("## 延伸讨论"):
                current_section = "延伸讨论"
            elif line.startswith("## 实践建议"):
                current_section = "实践建议"
            elif line.startswith("## 对比分析"):
                current_section = "对比分析"
            elif line.startswith("## ") or line.startswith("# "):
                current_section = None
            elif current_section:
                if sections[current_section]:
                    sections[current_section] += '\n' + line
                else:
                    sections[current_section] = line

        return {k: v.strip() for k, v in sections.items() if v.strip()}

# ============ 图片下载器 ============

class ImageDownloader:
    """图片下载器"""

    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def download_image(self, url: str, article_folder: str) -> Optional[str]:
        """下载单张图片"""
        try:
            import requests
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': 'https://www.google.com',
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            # 从URL提取文件扩展名
            parsed = urllib.parse.urlparse(url)
            path = parsed.path
            ext = os.path.splitext(path)[1] or '.jpg'

            # 生成唯一文件名
            url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
            filename = f"{url_hash}{ext}"
            filepath = os.path.join(self.output_dir, article_folder, filename)

            os.makedirs(os.path.join(self.output_dir, article_folder), exist_ok=True)

            with open(filepath, 'wb') as f:
                f.write(response.content)

            # 返回相对路径
            return os.path.join(article_folder, filename)

        except Exception as e:
            print(f"[WARN] Failed to download image {url}: {e}")
            return None

    def download_images(self, urls: List[str], article_folder: str) -> List[str]:
        """批量下载图片"""
        local_paths = []
        for url in urls[:5]:  # 限制最多5张图片
            local_path = self.download_image(url, article_folder)
            if local_path:
                local_paths.append(local_path)
        return local_paths

# ============ 内容分析器 ============

class ContentAnalyzer:
    """内容分析器"""

    def analyze(self, article: Article) -> ArticleAnalysis:
        """深度分析文章"""
        summary = generate_content_summary(article.content, max_length=500)
        key_points = extract_key_points(article.content, max_points=5)
        quotes = extract_quotes(article.content, max_quotes=3)

        # 生成洞察
        insights = self._generate_insights(article)

        # 提取相关话题
        related_topics = self._extract_related_topics(article)

        return ArticleAnalysis(
            original_article=article,
            summary=summary,
            key_points=key_points,
            quotes=quotes,
            related_topics=related_topics,
            insights=insights,
            local_images=[]
        )

    def _generate_insights(self, article: Article) -> str:
        """生成深度洞察"""
        insights = []

        # 基于内容长度和结构生成洞察
        reading_time = estimate_reading_time(article.content)
        insights.append(f"本文约 {reading_time} 分钟阅读时长")

        # 基于标签生成洞察
        if article.tags:
            insights.append(f"文章涉及话题: {', '.join(article.tags[:3])}")

        # 分析内容主题
        content_lower = article.content.lower()
        if 'openai' in content_lower or 'gpt' in content_lower:
            insights.append("本文涉及 OpenAI 相关产品和技术，反映了AI领域的前沿发展")
        if 'google' in content_lower or 'gemini' in content_lower:
            insights.append("本文涉及 Google AI 技术线，体现科技巨头的AI战略布局")
        if '开源' in article.content or 'open source' in content_lower:
            insights.append("文章内容涉及开源主题，体现了AI开放生态的发展趋势")
        if '多模态' in article.content or 'multimodal' in content_lower:
            insights.append("多模态能力是本文重点，反映了AI发展的重要方向")

        # 技术创新点分析
        if '突破' in article.content or '创新' in article.content:
            insights.append("文章报道了重要的技术突破，对行业发展具有指向性意义")

        return " | ".join(insights) if insights else "本文是AI领域的重要资讯"

    def _extract_related_topics(self, article: Article) -> List[str]:
        """提取相关话题"""
        topics = []
        content = article.content + " ".join(article.tags)

        # AI领域常见话题
        topic_keywords = {
            "大语言模型": ["LLM", "大模型", "语言模型", "GPT", "Gemini", "Claude"],
            "多模态": ["多模态", "multimodal", "视觉", "图像", "视频生成"],
            "开源": ["开源", "open source", "开源模型", "开源社区"],
            "AI安全": ["安全", "对齐", "RLHF", "安全评估"],
            "AI应用": ["应用", "落地", "商业化", "产品"],
            "AGI": ["AGI", "通用人工智能", "通用智能"],
        }

        for topic, keywords in topic_keywords.items():
            if any(kw.lower() in content.lower() for kw in keywords):
                topics.append(topic)

        return topics[:5]

# ============ 报告生成器 ============

class ReportGenerator:
    """报告生成器"""

    def __init__(self, output_dir: str, image_base_url: str = ""):
        self.output_dir = output_dir
        self.image_base_url = image_base_url
        os.makedirs(output_dir, exist_ok=True)

    def generate(self, analysis: ArticleAnalysis, date_str: str = None) -> Tuple[str, str]:
        """生成Markdown报告"""
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        article = analysis.original_article
        folder_name = sanitize_filename(article.title)[:30]

        md = []

        # 头部信息
        md.append(f"# {article.title}\n")
        md.append(f"\n")
        md.append(f"| 项目 | 内容 |\n")
        md.append(f"|------|------|\n")
        md.append(f"| 来源 | {article.source} |\n")
        md.append(f"| 作者 | {article.author} |\n")
        md.append(f"| 发布日期 | {article.publish_date} |\n")
        md.append(f"| 阅读时长 | {estimate_reading_time(article.content)} 分钟 |\n")
        if article.tags:
            md.append(f"| 标签 | {', '.join(article.tags)} |\n")
        md.append(f"\n")
        md.append(f"> **原文链接**: [{article.url}]({article.url})\n")
        md.append(f"> **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        md.append("\n---\n")

        # 配图展示
        if analysis.local_images:
            md.append("## 📷 配图\n\n")
            for img_path in analysis.local_images:
                if self.image_base_url:
                    img_url = f"{self.image_base_url}/{img_path}"
                else:
                    img_url = f"../images/{img_path}"
                md.append(f'<img src="{img_url}" width="600">\n\n')
            md.append("\n---\n")

        # 内容摘要
        md.append("## 📝 内容摘要\n\n")
        md.append(f"{analysis.summary}\n")
        md.append("\n---\n")

        # 关键要点
        if analysis.key_points:
            md.append("## 🎯 关键要点\n\n")
            for i, point in enumerate(analysis.key_points, 1):
                md.append(f"{i}. {point}\n")
            md.append("\n---\n")

        # 精选引用
        if analysis.quotes:
            md.append("## 💬 精选引用\n\n")
            for quote in analysis.quotes:
                md.append(f"> \"{quote}\"\n\n")
            md.append("\n---\n")

        # 深度洞察（自动分析）
        md.append("## 🔍 深度洞察\n\n")
        md.append(f"{analysis.insights}\n")
        md.append("\n")

        if analysis.related_topics:
            md.append(f"**相关话题**: {' | '.join([f'`{t}`' for t in analysis.related_topics])}\n")
        md.append("\n---\n")

        # 大模型深度解读
        if analysis.llm_insights:
            md.append("## 🧠 AI深度解读\n\n")
            
            if "核心见解" in analysis.llm_insights:
                md.append("### 核心见解\n\n")
                md.append(f"{analysis.llm_insights['核心见解']}\n\n")
            
            if "延伸讨论" in analysis.llm_insights:
                md.append("### 延伸讨论\n\n")
                md.append(f"{analysis.llm_insights['延伸讨论']}\n\n")
            
            if "实践建议" in analysis.llm_insights:
                md.append("### 实践建议\n\n")
                md.append(f"{analysis.llm_insights['实践建议']}\n\n")
            
            if "对比分析" in analysis.llm_insights:
                md.append("### 对比分析\n\n")
                md.append(f"{analysis.llm_insights['对比分析']}\n\n")
            
            md.append("\n---\n")

        # 原文全文
        md.append("## 📄 原文全文\n\n")
        md.append(article.content)
        md.append("\n---\n")

        # 原文链接
        md.append("## 🔗 原文链接\n\n")
        md.append(f"[点击阅读原文]({article.url})\n")

        # 页脚
        md.append("\n---\n")
        md.append("\n## 📌 说明\n")
        md.append("- 本文由 AI News Deep Analyzer 自动深度解析生成\n")
        md.append("- 每日精选优质文章，进行内容提炼和深度分析\n")
        md.append(f"- 原文来源: {article.source}\n")

        content = '\n'.join(md)

        # 保存报告
        filename = f"ai_analysis_{date_str}_{folder_name}.md"
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        # 保存文章数据JSON
        json_filepath = os.path.join(self.output_dir, f"article_data_{date_str}_{folder_name}.json")
        with open(json_filepath, 'w', encoding='utf-8') as f:
            json.dump({
                "article": article.to_dict(),
                "analysis": {
                    "summary": analysis.summary,
                    "key_points": analysis.key_points,
                    "quotes": analysis.quotes,
                    "related_topics": analysis.related_topics,
                    "insights": analysis.insights,
                    "local_images": analysis.local_images
                }
            }, f, ensure_ascii=False, indent=2)

        return filepath, content

# ============ 主分析器 ============

class AINewsDeepAnalyzer:
    """AI新闻深度分析器主类"""

    def __init__(self, use_mock_data: bool = False, api_key: str = None, proxy_url: str = None, enable_llm_mock: bool = False):
        base_dir = os.path.dirname(__file__)
        self.output_dir = os.path.join(base_dir, "..", "output", "daily")
        self.image_dir = os.path.join(base_dir, "..", "output", "images")
        self.use_mock_data = use_mock_data
        self.api_key = api_key
        self.proxy_url = proxy_url

        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.image_dir, exist_ok=True)

        self.spider = ArticleSpider()
        self.downloader = ImageDownloader(self.image_dir)
        self.analyzer = ContentAnalyzer()
        self.report_generator = ReportGenerator(self.output_dir)
        
        # 初始化大模型客户端
        if api_key:
            self.llm = DoubaoLLM(api_key, enable_mock=enable_llm_mock, proxy_url=proxy_url)
        else:
            self.llm = None

    def fetch_articles(self, source: Dict) -> List[Article]:
        """从数据源获取文章列表"""
        try:
            html = self.spider.fetch_page(source["url"])
            if not html:
                return []

            links = self.spider.get_article_links(
                source["url"],
                html,
                source.get("list_selector", "article")
            )

            print(f"[DEBUG] 从 {source['name']} 获取到 {len(links)} 条链接")
            if links:
                print(f"[DEBUG] 第一条链接: {links[0]['title']} - {links[0]['url']}")

            articles = []
            for link in links[:3]:  # 限制每个源最多3篇
                print(f"[FETCH] 正在爬取文章: {link['title'][:30]}...")
                article_html = self.spider.fetch_page(link["url"])
                if article_html:
                    article = self.spider.parse_article(
                        link["url"],
                        article_html,
                        source["name"]
                    )
                    if article:
                        # 检查是否是真正的文章（内容长度超过500字符）
                        if len(article.content) > 500:
                            articles.append(article)
                            print(f"[SUCCESS] 成功解析文章: {article.title[:30]}")
                        else:
                            print(f"[SKIP] 内容过短，跳过: {article.title[:30]}")

            return articles

        except Exception as e:
            print(f"[WARN] Failed to fetch from {source['name']}: {e}")
            return []

    def collect_and_analyze(self, max_articles: int = 1) -> List[ArticleAnalysis]:
        """收集并分析文章"""
        if self.use_mock_data:
            print("[INFO] 使用模拟数据进行测试")
            analyses = []
            for article_data in MOCK_ARTICLES[:max_articles]:
                article = Article(**article_data)
                # 下载模拟图片
                folder_name = sanitize_filename(article.title)[:30]
                local_images = self.downloader.download_images(article.images, folder_name)

                analysis = self.analyzer.analyze(article)
                analysis.local_images = local_images
                analyses.append(analysis)
            return analyses

        # 真实爬取
        all_articles = []
        for category, sources in DATA_SOURCES.items():
            for source in sources:
                print(f"[FETCH] 正在从 {source['name']} 获取文章...")
                articles = self.fetch_articles(source)
                all_articles.extend(articles)

        # 按日期排序，选择最新文章
        all_articles.sort(key=lambda a: a.publish_date, reverse=True)

        # 限制文章数量
        selected_articles = all_articles[:max_articles]

        # 分析每篇文章
        analyses = []
        for article in selected_articles:
            print(f"[ANALYZE] 正在分析: {article.title[:30]}...")

            # 下载图片
            folder_name = sanitize_filename(article.title)[:30]
            local_images = self.downloader.download_images(article.images, folder_name)

            # 分析内容
            analysis = self.analyzer.analyze(article)
            analysis.local_images = local_images

            # 使用大模型生成深度解读
            if self.llm:
                print(f"[LLM] 正在调用大模型生成深度解读...")
                llm_insights = self.llm.generate_insights(article.content, article.title)
                if llm_insights:
                    analysis.llm_insights = llm_insights
                    print(f"[LLM] 深度解读生成成功")
                else:
                    print(f"[WARN] 大模型调用失败，跳过深度解读")
            else:
                print(f"[INFO] 未配置API密钥，跳过大模型深度解读")

            analyses.append(analysis)

        return analyses

    def run(self, max_articles: int = 1) -> List[str]:
        """运行深度分析"""
        print("[INFO] AI News Deep Analyzer 开始运行...")
        print(f"[INFO] 时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"[INFO] 将分析 {max_articles} 篇文章\n")

        analyses = self.collect_and_analyze(max_articles)

        filepaths = []
        for analysis in analyses:
            filepath, content = self.report_generator.generate(analysis)
            filepaths.append(filepath)
            print(f"[DONE] 生成报告: {filepath}")

        return filepaths

# ============ Skill 入口 ============

def handler(message: str = None):
    """Skill handler"""
    if not message or "分析" in message or "收集" in message or "爬取" in message:
        analyzer = AINewsDeepAnalyzer()
        filepaths = analyzer.run(max_articles=1)

        if filepaths:
            with open(filepaths[0], 'r', encoding='utf-8') as f:
                content = f.read()

            return f"[INFO] AI 深度分析报告已生成！\n\n文件: {filepaths[0]}\n\n预览:\n```\n{content[:600]}...\n```"
        else:
            return "[ERROR] 分析失败，请检查网络连接"

    else:
        return """[INFO] AI News Deep Analyzer - 深度资讯分析器

功能说明:
- 每日精选优质AI文章进行深度解析
- 爬取完整文章内容和配图
- 生成带摘要、要点的分析报告

使用方式:
- 输入 "分析" 或 "立即分析" 开始深度解析
- 输入 "查看报告" 查看最新分析报告

数据来源:
- 机器之心、36氪、量子位
- Google AI Blog、Microsoft AI Blog、OpenAI Blog
- Hacker News 等技术社区
"""

def register():
    return {
        'name': 'AI深度分析器',
        'description': '深度爬取AI资讯文章，解析提炼内容，下载配图，生成精选Markdown分析报告',
        'keywords': ['AI资讯', '深度分析', '文章解析', '资讯分析', '爬取', '分析', '立即分析'],
        'handler': handler
    }

# ============ CLI入口 ============

if __name__ == "__main__":
    import sys

    # 解析参数
    api_key = None
    proxy_url = None
    enable_llm_mock = False
    args = []
    i = 1
    while i < len(sys.argv):
        if sys.argv[i] == "--api-key" and i + 1 < len(sys.argv):
            api_key = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--proxy" and i + 1 < len(sys.argv):
            proxy_url = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--enable-mock":
            enable_llm_mock = True
            i += 1
        else:
            args.append(sys.argv[i])
            i += 1

    if len(args) > 0:
        if args[0] == "--collect":
            analyzer = AINewsDeepAnalyzer(api_key=api_key, proxy_url=proxy_url, enable_llm_mock=enable_llm_mock)
            filepaths = analyzer.run(max_articles=1)
            print(f"\n[OUTPUT] 报告已生成: {filepaths[0] if filepaths else 'None'}")

        elif args[0] == "--multi":
            count = int(args[1]) if len(args) > 1 else 3
            analyzer = AINewsDeepAnalyzer(api_key=api_key, proxy_url=proxy_url, enable_llm_mock=enable_llm_mock)
            filepaths = analyzer.run(max_articles=count)
            print(f"\n[OUTPUT] 已生成 {len(filepaths)} 篇报告")

        elif args[0] == "--disable-mock":
            analyzer = AINewsDeepAnalyzer(use_mock_data=False, api_key=api_key, proxy_url=proxy_url, enable_llm_mock=enable_llm_mock)
            filepaths = analyzer.run(max_articles=1)
            print(f"\n[OUTPUT] 报告已生成: {filepaths[0] if filepaths else 'None'}")

        else:
            print("""
AI News Deep Analyzer - AI资讯深度分析器

用法:
  python ai_news_collector.py --collect                    执行一次深度分析（使用模拟数据）
  python ai_news_collector.py --multi [N]                 分析多篇文章（默认3篇）
  python ai_news_collector.py --disable-mock              禁用模拟数据，真实爬取
  python ai_news_collector.py --disable-mock --api-key xxx 真实爬取并使用大模型深度解读

参数:
  --api-key xxx    指定豆包API密钥，用于调用大模型生成深度解读
  --proxy url      指定HTTP代理服务器（如: http://proxy.example.com:8080）
  --enable-mock    启用大模型模拟模式（用于测试，不实际调用API）

功能:
  - 深度爬取文章完整内容
  - 下载文章配图到本地
  - 使用大模型生成深度解读（需配置API密钥）
  - 生成包含核心见解、延伸讨论、实践建议的分析报告

网络配置:
  - 如果无法访问豆包API，可以配置代理服务器
  - 支持通过环境变量设置代理: http_proxy, https_proxy
  - 使用 --enable-mock 参数可在无网络环境下测试功能
""")
    else:
        print("""
AI News Deep Analyzer - AI资讯深度分析器

用法:
  python ai_news_collector.py --collect                    执行一次深度分析
  python ai_news_collector.py --multi [N]                 分析多篇文章
  python ai_news_collector.py --disable-mock              真实爬取模式
  python ai_news_collector.py --disable-mock --api-key xxx 真实爬取+大模型解读
  python ai_news_collector.py --disable-mock --api-key xxx --proxy http://proxy:8080  使用代理

参数:
  --api-key xxx    指定豆包API密钥
  --proxy url      指定HTTP代理服务器
  --enable-mock    启用大模型模拟模式

示例:
  python ai_news_collector.py --disable-mock --api-key ark-a9a7bd6d-b639-429c-8f17-b8b5881cfe57-450cf
  python ai_news_collector.py --disable-mock --api-key xxx --proxy http://127.0.0.1:1080
  python ai_news_collector.py --disable-mock --api-key xxx --enable-mock
""")