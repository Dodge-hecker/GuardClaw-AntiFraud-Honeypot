from pydantic import BaseModel, Field


class ExtractedIntel(BaseModel):
    scam_type: str = Field(description="识别出的诈骗类型，如：虚假租房、非法换汇、刷单兼职、代课代签、非法写真")
    risk_level: int = Field(description="风险评分 1-10")
    bank_accounts_or_wallets: list[str] = Field(default_factory=list, description="套出的银行卡号、支付宝号、微信号、虚拟币地址或收款码信息")
    phishing_urls: list[str] = Field(default_factory=list, description="骗子发送的可疑链接或小众软件下载网址")
    diversion_platforms: list[str] = Field(default_factory=list, description="骗子试图引流转移的小众聊天软件名称、群号或外部联系方式")
    gang_and_process_intel: list[str] = Field(default_factory=list, description="非资金类线索：如对接人称呼、培训群特征、作案话术规律、洗钱手法")


class ReplyBubble(BaseModel):
    quote_text: str | None = Field(
        default=None,
        description="仅当对方本轮连发了2条及以上消息、需要精准指向其中某一句时，填入对方原话片段；对方只发1条消息时必须填 null"
    )
    content: str = Field(description="单条微信短消息气泡内容，内部正常使用逗号，句末不加句号，严禁用空格代替标点")
    sticker: str | None = Field(
        default=None,
        description="可选表情包ID，仅在情绪强烈时偶尔使用（约25%概率），必须从以下固定key中选择或填null：'shivering'(瑟瑟发抖), 'poor'(生活费见底), 'cracked'(转账失败裂开), 'thinking'(纠结挠头), 'thanks'(乖巧谢谢哥), 'peek'(暗中观察)"
    )


class HoneypotTurnResponse(BaseModel):
    current_stage: str = Field(
        description="当前策略阶段：1-建立信任 / 2-制造付款障碍 / 3-诱导暴露收款方式 / 4-模拟转账失败与多账户收割 / 5-情报重心转移与软着陆留钩"
    )
    action_delay_seconds: int = Field(
        description="模拟真人在手机上完成本轮动作加首句打字所需的秒数：普通短回复3-5秒；纠结思考6-9秒；切出聊天去扫码/打开银行App试转账/尝试下载小众App失败12-18秒"
    )
    internal_monologue: str = Field(description="AI的内心独白：分析骗子意图、计算已收集账户数、判断是否触发防循环熔断")
    reply_bubbles: list[ReplyBubble] = Field(
        description="拆分成1到3条连续发送的短消息气泡，模拟真人分条打字发送习惯"
    )
    intel: ExtractedIntel
