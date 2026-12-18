from collections.abc import Iterable, Sequence
from dataclasses import dataclass
import json
import re
from typing import TYPE_CHECKING, Any, Literal, NotRequired, TypedDict, Union
from typing_extensions import override

from nonebot.adapters import Message as BaseMessage
from nonebot.adapters import MessageSegment as BaseMessageSegment

from .models import Mention, ReplyMention

# 仅接收消息时存在的字段，这些信息在上传文件时提供，发送消息时不传
_RECEIVE_ONLY_FIELDS = {
    "audio": {"duration"},
    "media": {"file_name", "duration"},
    "file": {"file_name"},
}
# 发送消息支持的消息类型
_MSG_TYPES = {
    "text",
    "post",
    "image",
    "interactive",
    "share_chat",
    "share_user",
    "audio",
    "media",
    "file",
    "sticker",
    "system",
}
# 富文本支持的节点
_POST_TAGS = {"text", "a", "at", "img", "media", "emotion", "code_block", "hr", "md"}
# 富文本中必须独占一个段落的节点
_STANDALONE_POST_TAGS = {"img", "media"}
# 视为文本的消息段，链接和代码块取其中的文字
_TEXT_TYPES = {"text", "post", "a", "code_block"}


class MessageSegment(BaseMessageSegment["Message"]):
    """
    飞书 协议 MessageSegment 适配。具体方法参考协议消息段类型或源码。
    """

    @classmethod
    @override
    def get_message_class(cls) -> type["Message"]:
        return Message

    @override
    def is_text(self) -> bool:
        return self.type in _TEXT_TYPES

    @override
    def __str__(self) -> str:
        if self.is_text():
            return self.data.get("text", "")

        return ""

    @override
    def __add__(self, other: Union[str, "MessageSegment", Iterable["MessageSegment"]]) -> "Message":
        return Message(self) + (MessageSegment.text(other) if isinstance(other, str) else other)

    @override
    def __radd__(self, other: Union[str, "MessageSegment", Iterable["MessageSegment"]]) -> "Message":
        return (MessageSegment.text(other) if isinstance(other, str) else Message(other)) + self

    @staticmethod
    def text(text: str) -> "Text":
        return Text("text", {"text": str(text)})

    @staticmethod
    def at(user_id: str):
        return At("at", {"user_id": user_id})

    @staticmethod
    def post(title: str, content: list[list[dict[str, Any]]]) -> "Post":
        return Post("post", data={"title": title, "content": content})

    @staticmethod
    def image(image_key: str) -> "Image":
        return Image("image", {"image_key": image_key})

    @staticmethod
    def interactive(
        header: "InteractiveHeader",
        config: "InteractiveConfig",
        elements: list[dict[str, Any]] | None = None,
        i18n_elements: list[dict[str, Any]] | None = None,
    ):
        elements_key = "elements" if elements else "i18n_elements"
        elements_value = elements or i18n_elements

        return Interactive(
            "interactive",
            {
                "header": header,
                elements_key: elements_value,
                "config": config,
            },
        )

    @staticmethod
    def interactive_template(template_id: str, template_variable: dict[str, Any]) -> "InteractiveTemplate":
        return InteractiveTemplate(
            "interactive",
            {
                "type": "template",
                "data": {
                    "template_id": template_id,
                    "template_variable": template_variable,
                },
            },
        )

    @staticmethod
    def todo(task_id: str, summary: "_PostData", due_time: str):
        return Todo("todo", {"task_id": task_id, "summary": summary, "due_time": due_time})

    @staticmethod
    def hongbao(text: str) -> "Hongbao":
        return Hongbao("hongbao", {"text": text})

    @staticmethod
    def system(template: str, from_user: list[str], to_chatters: list[str]) -> "System":
        """接收到的系统消息，不能用于发送，发送分割线请使用 `system_divider`。"""
        return System(
            "system",
            {"template": template, "from_user": from_user, "to_chatters": to_chatters},
        )

    @staticmethod
    def system_divider(
        text: str,
        i18n_text: dict[str, str] | None = None,
        need_rollup: bool = False,
    ) -> "SystemDivider":
        """分割线系统消息，目前仅在机器人与用户的单聊中生效，需要 `im:message:send_sys_msg` 权限。"""
        divider_text: _SystemDividerText = {"text": text}
        if i18n_text:
            divider_text["i18n_text"] = i18n_text

        data: _SystemDividerData = {"type": "divider", "params": {"divider_text": divider_text}}
        if need_rollup:
            data["options"] = {"need_rollup": need_rollup}

        return SystemDivider("system", data)

    @staticmethod
    def location(name: str, longitude: str, latitude: str) -> "Location":
        return Location(
            "location",
            {"name": name, "longitude": longitude, "latitude": latitude},
        )

    @staticmethod
    def video_chat(topic: str, start_time: str):
        return VideoChat(
            "video_chat",
            {"topic": topic, "start_time": start_time},
        )

    @staticmethod
    def share_chat(chat_id: str) -> "MessageSegment":
        return ShareChat("share_chat", {"chat_id": chat_id})

    @staticmethod
    def share_user(user_id: str) -> "MessageSegment":
        return ShareUser("share_user", {"user_id": user_id})

    @staticmethod
    def audio(file_key: str, duration: int | None = None) -> "MessageSegment":
        return Audio("audio", {"file_key": file_key, "duration": duration})

    @staticmethod
    def media(
        file_key: str,
        image_key: str | None = None,
        file_name: str | None = None,
        duration: int | None = None,
    ) -> "MessageSegment":
        return Media(
            "media",
            {
                "file_key": file_key,
                "image_key": image_key,
                "file_name": file_name,
                "duration": duration,
            },
        )

    @staticmethod
    def file(file_key: str, file_name: str | None = None) -> "MessageSegment":
        return File("file", {"file_key": file_key, "file_name": file_name})

    @staticmethod
    def folder(file_key: str, file_name: str) -> "MessageSegment":
        return Folder("folder", {"file_key": file_key, "file_name": file_name})

    @staticmethod
    def sticker(file_key: str) -> "MessageSegment":
        return Sticker("sticker", {"file_key": file_key})

    def to_content(self) -> dict[str, Any]:
        """转换为发送时的消息内容，省略未设置和仅接收时存在的字段，不修改消息段本身。"""
        receive_only = _RECEIVE_ONLY_FIELDS.get(self.type, ())
        return {key: value for key, value in self.data.items() if value is not None and key not in receive_only}

    def to_post(self) -> dict[str, Any]:
        """转换为富文本（post）消息节点，不修改消息段本身。富文本不支持该消息段时抛出 `ValueError`。"""
        tag = "img" if self.type == "image" else self.type
        if tag not in _POST_TAGS:
            raise ValueError(f"Cannot use {self.type!r} segment in a post message, send it as a separate message")

        return {"tag": tag, **self.to_content()}


class _TextData(TypedDict):
    text: str


@dataclass
class Text(MessageSegment):
    if TYPE_CHECKING:
        data: _TextData

    @override
    def __str__(self) -> str:
        return self.data["text"]


class _AtData(TypedDict):
    user_id: str


@dataclass
class At(MessageSegment):
    if TYPE_CHECKING:
        data: _AtData

    @override
    def __str__(self) -> str:
        return f"@{self.data['user_id']}"


class _ImageData(TypedDict):
    image_key: str


@dataclass
class Image(MessageSegment):
    if TYPE_CHECKING:
        data: _ImageData

    @override
    def __str__(self) -> str:
        return f"[image:{self.data['image_key']!r}]"


class InteractiveHeaderTitle(TypedDict):
    tag: Literal["plain_text"]
    content: str | None
    i18n: dict[str, str] | None
    template: str | None


class InteractiveHeader(TypedDict):
    title: InteractiveHeaderTitle


class InteractiveConfig(TypedDict):
    enable_forward: bool | None
    update_multi: bool | None


class _InteractiveData(TypedDict):
    header: InteractiveHeader
    elements: list[dict[str, Any]] | None
    i18n_elements: list[dict[str, Any]] | None
    config: InteractiveConfig


class Interactive(MessageSegment):
    if TYPE_CHECKING:
        data: _InteractiveData

    @override
    def __str__(self) -> str:
        return f"[interactive:{self.data!r}]"


class ReceivedInteractive(Interactive):
    """接收到的卡片，结构与发送时不同，不能用于发送，发送卡片请使用 `MessageSegment.interactive`。"""


class _InteractiveTemplateDetail(TypedDict):
    template_id: str
    template_variable: dict[str, Any]


class _InteractiveTemplateData(TypedDict):
    type: Literal["template"]
    data: _InteractiveTemplateDetail


@dataclass
class InteractiveTemplate(MessageSegment):
    if TYPE_CHECKING:
        data: _InteractiveTemplateData

    @override
    def __str__(self) -> str:
        return f"[interactive_template:{self.data!r}]"


class _ShareChatData(TypedDict):
    chat_id: str


@dataclass
class ShareChat(MessageSegment):
    if TYPE_CHECKING:
        data: _ShareChatData

    @override
    def __str__(self) -> str:
        return f"[share_chat:{self.data['chat_id']!r}]"


class _ShareUserData(TypedDict):
    user_id: str


@dataclass
class ShareUser(MessageSegment):
    if TYPE_CHECKING:
        data: _ShareUserData

    @override
    def __str__(self) -> str:
        return f"[share_user:{self.data['user_id']!r}]"


class _AudioData(TypedDict):
    file_key: str
    duration: int | None


@dataclass
class Audio(MessageSegment):
    if TYPE_CHECKING:
        data: _AudioData

    @override
    def __str__(self) -> str:
        return f"[audio:{self.data!r}]"


class _MediaData(TypedDict):
    file_key: str
    image_key: str | None
    file_name: str | None
    duration: int | None


@dataclass
class Media(MessageSegment):
    if TYPE_CHECKING:
        data: _MediaData

    @override
    def __str__(self) -> str:
        return f"[media:{self.data['file_key']!r}]"


class _FileData(TypedDict):
    file_key: str
    file_name: str | None


@dataclass
class File(MessageSegment):
    if TYPE_CHECKING:
        data: _FileData

    @override
    def __str__(self) -> str:
        return f"[file:{self.data!r}]"


class _FolderData(TypedDict):
    file_key: str
    file_name: str | None


@dataclass
class Folder(MessageSegment):
    if TYPE_CHECKING:
        data: _FolderData

    @override
    def __str__(self) -> str:
        return f"[folder:{self.data!r}]"


class _StickerData(TypedDict):
    file_key: str


@dataclass
class Sticker(MessageSegment):
    if TYPE_CHECKING:
        data: _StickerData

    @override
    def __str__(self) -> str:
        return f"[sticker:{self.data['file_key']!r}]"


class PostMessageNode(TypedDict):
    tag: str


class PostMessageNodeStylable(TypedDict):
    style: list[Literal["bold", "underline", "lineThrough", "italic"]] | None


class PostText(PostMessageNode, PostMessageNodeStylable):
    text: str
    un_escape: bool | None


class PostA(PostMessageNode, PostMessageNodeStylable):
    text: str
    href: str


class PostAt(PostMessageNode, PostMessageNodeStylable):
    user_id: str
    user_name: str | None


class PostImg(PostMessageNode):
    image_key: str


class PostMedia(PostMessageNode):
    file_key: str
    image_key: str | None


class PostEmotion(PostMessageNode):
    emoji_type: str


class _PostData(TypedDict):
    title: str
    content: list[list[dict[str, Any]]]


@dataclass
class Post(MessageSegment):
    if TYPE_CHECKING:
        data: _PostData

    @override
    def __str__(self) -> str:
        content_string = ""
        if self.data["title"]:
            content_string += self.data["title"] + "\n"

        for line in self.data["content"]:
            for seg in line:
                if seg["tag"] == "text":
                    content_string += seg.get("text", "")

                elif seg["tag"] == "a":
                    content_string += seg.get("href", "") + " " + seg.get("text", "")

                elif seg["tag"] == "at":
                    content_string += "@" + seg.get("user_id", "")

                else:
                    curr_seg_str_list = []
                    for key, value in seg.items():
                        if key == "tag":
                            continue
                        curr_seg_str_list.append(f"{key}:{value}")

                    curr_seg_str = ",".join(curr_seg_str_list)
                    content_string += f"[{seg['tag']}:{curr_seg_str}]"

            content_string += "\n"

        content_string = content_string.strip()

        return content_string


class _SystemData(TypedDict):
    template: str
    from_user: list[str]
    to_chatters: list[str]


@dataclass
class System(MessageSegment):
    if TYPE_CHECKING:
        data: _SystemData

    @override
    def __str__(self) -> str:
        return f"[system:{self.data!r}]"


class _SystemDividerText(TypedDict):
    text: str
    i18n_text: NotRequired[dict[str, str]]


class _SystemDividerParams(TypedDict):
    divider_text: _SystemDividerText


class _SystemDividerOptions(TypedDict):
    need_rollup: bool


class _SystemDividerData(TypedDict):
    type: Literal["divider"]
    params: _SystemDividerParams
    options: NotRequired[_SystemDividerOptions]


@dataclass
class SystemDivider(MessageSegment):
    if TYPE_CHECKING:
        data: _SystemDividerData

    @override
    def __str__(self) -> str:
        return f"[system_divider:{self.data['params']['divider_text']['text']!r}]"


class _LocationData(TypedDict):
    name: str
    longitude: str
    latitude: str


@dataclass
class Location(MessageSegment):
    if TYPE_CHECKING:
        data: _LocationData

    @override
    def __str__(self) -> str:
        return f"[location:{self.data!r}]"


class _VideoChatData(TypedDict):
    topic: str
    start_time: str


@dataclass
class VideoChat(MessageSegment):
    if TYPE_CHECKING:
        data: _VideoChatData

    @override
    def __str__(self) -> str:
        return f"[video_chat:{self.data!r}]"


class _TodoData(TypedDict):
    task_id: str
    summary: _PostData
    due_time: str


@dataclass
class Todo(MessageSegment):
    if TYPE_CHECKING:
        data: _TodoData

    @override
    def __str__(self) -> str:
        return f"[todo:{self.data!r}]"


class _VoteData(TypedDict):
    topic: str
    options: list[str]


@dataclass
class Vote(MessageSegment):
    if TYPE_CHECKING:
        data: _VoteData

    @override
    def __str__(self) -> str:
        return f"[vote:{self.data!r}]"


class _HongbaoData(TypedDict):
    text: str


@dataclass
class Hongbao(MessageSegment):
    if TYPE_CHECKING:
        data: _HongbaoData

    @override
    def __str__(self) -> str:
        return f"[hongbao:{self.data['text']!r}]"


class _CalendarData(TypedDict):
    summary: str
    start_time: str
    end_time: str


@dataclass
class ShareCalendarEvent(MessageSegment):
    if TYPE_CHECKING:
        data: _CalendarData

    @override
    def __str__(self) -> str:
        return f"[share_calendar_event:{self.data!r}]"


class Calendar:
    if TYPE_CHECKING:
        data: _CalendarData

    @override
    def __str__(self) -> str:
        return f"[calendar:{self.data!r}]"


class GeneralCalendar:
    if TYPE_CHECKING:
        data: _CalendarData

    @override
    def __str__(self) -> str:
        return f"[general_calendar:{self.data!r}]"


# 接收消息的内容结构与发送时不完全相同，飞书也可能增加字段，所以直接保留原始内容，不作为 builder 的参数
_RECEIVED_SEGMENTS: dict[str, type[MessageSegment]] = {
    "image": Image,
    "interactive": ReceivedInteractive,
    "share_chat": ShareChat,
    "share_user": ShareUser,
    "audio": Audio,
    "media": Media,
    "file": File,
    "folder": Folder,
    "sticker": Sticker,
    "system": System,
    "location": Location,
    "video_chat": VideoChat,
    "todo": Todo,
    "hongbao": Hongbao,
}


# 接收到的富文本节点 -> 消息段，img 与单独发送的图片一样记为 image
_RECEIVED_POST_NODES: dict[str, tuple[str, type[MessageSegment]]] = {
    "text": ("text", Text),
    "at": ("at", At),
    "img": ("image", Image),
    "media": ("media", Media),
}


def _mention_id(mention: Mention | ReplyMention) -> str:
    # 事件中的 id 是包含各类 id 的对象，获取消息接口返回的是按 id_type 给出的单个 id
    return mention.id.open_id if isinstance(mention, Mention) else mention.id


def _post_node_to_segment(node: dict[str, Any], at_key_to_id: dict[str, str]) -> MessageSegment:
    tag = node.get("tag", "")
    # 接收到的节点常带有空的 style 列表，去掉后相邻的纯文本才能合并
    data = {key: value for key, value in node.items() if key != "tag" and value is not None and value != []}

    if tag == "at":
        # 接收到的 at 节点中 user_id 是 `@_user_1` 这样的 key，与文本消息一样换成 mentions 中的 id
        user_id: str = data.get("user_id", "")
        data["user_id"] = at_key_to_id.get(user_id.removeprefix("@"), user_id)

    seg_type, segment_class = _RECEIVED_POST_NODES.get(tag, (tag, MessageSegment))
    return segment_class(seg_type, data)


def _deserialize_post(content: dict[str, Any], at_key_to_id: dict[str, str]) -> "Message":
    """把接收到的富文本展开为消息段。

    段落之间以换行分隔，标题作为第一行。展开后 @、图片与文字和文本消息中的一致，
    @ 检测与命令匹配可以直接使用，再次发送时 `Message.serialize` 会重新组合为富文本。
    """
    paragraphs: list[list[dict[str, Any]]] = []
    if title := content.get("title"):
        paragraphs.append([{"tag": "text", "text": title}])
    paragraphs.extend(content.get("content") or [])

    segments: list[MessageSegment] = []
    for index, paragraph in enumerate(paragraphs):
        if index:
            segments.append(Text("text", {"text": "\n"}))
        segments.extend(_post_node_to_segment(node, at_key_to_id) for node in paragraph)

    msg = Message()
    for seg in segments:
        # 合并相邻的纯文本，带样式的文本保持独立
        last = msg[-1] if msg else None
        if (
            seg.type == "text"
            and seg.data.keys() == {"text"}
            and last is not None
            and last.type == "text"
            and last.data.keys() == {"text"}
        ):
            msg[-1] = Text("text", {"text": last.data["text"] + seg.data["text"]})
        else:
            msg.append(seg)
    return msg


class Message(BaseMessage[MessageSegment]):
    """
    飞书 协议 Message 适配。
    """

    @classmethod
    @override
    def get_segment_class(cls) -> type[MessageSegment]:
        return MessageSegment

    @override
    def __add__(self, other: Union[str, "MessageSegment", Iterable["MessageSegment"]]) -> "Message":
        return super().__add__(MessageSegment.text(other) if isinstance(other, str) else other)

    @override
    def __radd__(self, other: Union[str, "MessageSegment", Iterable["MessageSegment"]]) -> "Message":
        return super().__radd__(MessageSegment.text(other) if isinstance(other, str) else other)

    @staticmethod
    @override
    def _construct(msg: str) -> Iterable[MessageSegment]:
        yield Text("text", {"text": msg})

    def serialize(self) -> tuple[str, str]:
        for seg in self:
            if isinstance(seg, System):
                raise ValueError("Cannot send a received system message, use MessageSegment.system_divider instead")

            if isinstance(seg, ReceivedInteractive):
                raise ValueError("Cannot send a received card, use MessageSegment.interactive instead")

            if seg.type not in _MSG_TYPES and seg.type not in _POST_TAGS:
                raise ValueError(f"Cannot send {seg.type!r} segment, Feishu does not support it in outgoing messages")

        # types without their own msg_type, such as `at`, can only be sent as post nodes
        if len(self) >= 2 or (len(self) == 1 and self[0].type not in _MSG_TYPES):
            title = ""
            content: list[list[dict[str, Any]]] = []

            for seg in self:
                if isinstance(seg, Post):
                    title = seg.data["title"]
                    # copy each line, later segments are appended to the last one
                    content.extend(list(line) for line in seg.data["content"])

                else:
                    node = seg.to_post()
                    if (
                        not content
                        or node["tag"] in _STANDALONE_POST_TAGS
                        or any(item.get("tag") in _STANDALONE_POST_TAGS for item in content[-1])
                    ):
                        content.append([node])
                    else:
                        content[-1].append(node)

            return "post", json.dumps({"zh_cn": {"title": title, "content": content}}, ensure_ascii=False)

        elif len(self) == 1:
            if self[0].type == "post":
                return "post", json.dumps({"zh_cn": self[0].data}, ensure_ascii=False)

            return self[0].type, json.dumps(self[0].to_content(), ensure_ascii=False)
        else:
            raise ValueError("Cannot serialize empty message")

    @staticmethod
    def deserialize(
        content: str,
        mentions: Sequence[Mention | ReplyMention] | None,
        message_type: str,
    ) -> "Message":
        """解析接收到的消息内容。

        `mentions` 可以是事件中的 `Mention`，也可以是获取消息接口返回的 `ReplyMention`，
        `@_user_1` 这样的 key 会换成对应的 id。富文本会展开为文字、@、图片等消息段。
        """
        msg = Message()
        parsed_content = json.loads(content)
        at_key_to_id = {
            # wipeout @ at the start of key
            mention.key[1:]: _mention_id(mention)
            for mention in (mentions or [])
        }

        if message_type == "text":
            text: str = parsed_content["text"]
            text_begin = 0

            if at_key_to_id:
                # longer keys first, so `_user_1` won't match the start of `_user_10`
                keys_pattern = "|".join(re.escape(k) for k in sorted(at_key_to_id, key=len, reverse=True))
                for embed in re.finditer(
                    rf"@(?P<key>{keys_pattern})",
                    text,
                ):
                    matched: str = text[text_begin : embed.pos + embed.start()]
                    if matched:
                        msg.extend(Message(Text("text", {"text": matched})))

                    text_begin = embed.pos + embed.end()
                    msg.extend(
                        Message(
                            At(
                                "at",
                                {"user_id": at_key_to_id[embed.group("key")]},
                            )
                        )
                    )

            matched = text[text_begin:]
            if matched:
                msg.append(Text("text", {"text": text[text_begin:]}))

        elif message_type == "post":
            msg.extend(_deserialize_post(parsed_content, at_key_to_id))

        else:
            segment_class = _RECEIVED_SEGMENTS.get(message_type, MessageSegment)
            msg.append(segment_class(message_type, parsed_content))

        return msg

    @override
    def extract_plain_text(self) -> str:
        text_list: list[str] = []
        for seg in self:
            if seg.is_text():
                text_list.append(str(seg))

        return "".join(text_list)
