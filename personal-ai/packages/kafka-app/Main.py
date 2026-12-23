import argparse
from rich.console import Console
from rich.prompt import Prompt

from core.llm import KafkaLLM
from config import CHARACTER_NAME, USER_NAME, WAKE_PHRASE

console = Console()


def main():
    parser = argparse.ArgumentParser(description="Kafka personal companion")
    parser.add_argument("--voice", action="store_true", help="Bật STT/TTS (mặc định chỉ chat chữ)")
    args = parser.parse_args()

    console.print(f"[bold magenta]  {CHARACTER_NAME} đã thức tỉnh...[/bold magenta]")
    console.print("[dim]Nhập 'thoát', 'exit', hoặc 'quit' để kết thúc cuộc trò chuyện.[/dim]\n")
    kafka = KafkaLLM()
    tts = stt = None
    use_voice = False

    if args.voice:
        try:
            from core.tts import KafkaTTS
            from core.stt import KafkaSTT
            tts = KafkaTTS()
            stt = KafkaSTT()
            use_voice = stt.is_ready
        except Exception as e:
            console.print(f"[yellow]Voice chưa sẵn sàng — chuyển sang chat chữ: {e}[/yellow]")

    if args.voice and not use_voice:
        console.print("[yellow]⚠️  STT chưa sẵn sàng — đang dùng chế độ chữ.[/yellow]")
    elif use_voice and tts is not None and not tts.is_ready:
        console.print("[yellow]⚠️  TTS chưa sẵn sàng — chỉ trả lời bằng chữ.[/yellow]")
    elif use_voice:
        console.print("[green]🎙️  Voice đã sẵn sàng.[/green]")
        if WAKE_PHRASE:
            console.print(f"[dim]Từ khóa đánh thức: '{WAKE_PHRASE}' — chỉ phản hồi khi nghe thấy từ này.[/dim]")

    def farewell():
        console.print(f"[bold magenta]{CHARACTER_NAME}:[/bold magenta] Hẹn gặp lại bạn. Khi nào muốn tiếp tục thì mình ở đây.")

    def respond(text: str):
        with console.status("[bold yellow]Kafka đang suy nghĩ...[/bold yellow]", spinner="dots"):
            response = kafka.chat(text)
        console.print(f"[bold magenta]{CHARACTER_NAME}:[/bold magenta] {response}\n")
        if tts is not None and tts.is_ready:
            tts.speak(response)

    while True:
        try:
            if use_voice:
                text = stt.listen_once(duration=5.0)
                if not text:
                    continue
                console.print(f"[bold cyan]{USER_NAME} (giọng nói):[/bold cyan] {text}")
                if text.lower().strip() in ["exit", "quit", "thoát"]:
                    farewell()
                    break
                if WAKE_PHRASE and WAKE_PHRASE.lower() not in text.lower():
                    console.print("[dim](Bỏ qua — không có từ khóa đánh thức)[/dim]")
                    continue
                respond(text)
            else:
                user_input = Prompt.ask(f"[bold cyan]{USER_NAME}[/bold cyan]").strip()
                if user_input.lower() in ["exit", "quit", "thoát"]:
                    farewell()
                    break
                if user_input:
                    respond(user_input)
        except KeyboardInterrupt:
            console.print("\n[red]Đã dừng chương trình.[/red]")
            break
        except Exception as e:
            console.print(f"[red]Đã xảy ra lỗi: {e}[/red]")


if __name__ == "__main__":
    main()
