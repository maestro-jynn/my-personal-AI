from rich.console import Console
from rich.prompt import Prompt

from core.llm import KafkaLLM
from core.tts import KafkaTTS
from core.stt import KafkaSTT
from config import CHARACTER_NAME, USER_NAME, WAKE_PHRASE

console = Console()


def main():
    console.print(f"[bold magenta]  {CHARACTER_NAME} đã thức tỉnh...[/bold magenta]")
    console.print("[dim]Nhập 'thoát', 'exit', hoặc 'quit' để kết thúc cuộc trò chuyện.[/dim]\n")

    # Khởi tạo não bộ (Kafka LLM)
    kafka = KafkaLLM()

    # Khởi tạo giọng nói (TTS)
    tts = KafkaTTS()
    if not tts.is_ready:
        console.print("[yellow]⚠️  TTS chưa sẵn sàng — chỉ trả lời bằng chữ.[/yellow]")
    else:
        console.print("[green]🎙️  Giọng nói đã sẵn sàng.[/green]")

    # Khởi tạo nhận diện giọng nói (STT) - tùy chọn
    stt = KafkaSTT()
    use_voice = stt.is_ready
    if not use_voice:
        console.print("[yellow]⚠️  STT chưa sẵn sàng — dùng chế độ gõ chữ.[/yellow]")
    else:
        console.print("[green]🎤  Nhận diện giọng nói đã sẵn sàng (nói 'thoát' để kết thúc).[/green]")
        if WAKE_PHRASE:
            console.print(f"[dim]Tu khoa danh thuc: '{WAKE_PHRASE}' — chỉ phản hồi khi nghe thấy từ này.[/dim]")

    def respond(text: str):
        """Đưa văn bản vào Kafka, in + đọc to câu trả lời."""
        with console.status("[bold yellow]Kafka đang suy nghĩ...[/bold yellow]", spinner="dots"):
            response = kafka.chat(text)
        console.print(f"[bold magenta]{CHARACTER_NAME}:[/bold magenta] {response}\n")
        if tts.is_ready:
            tts.speak(response)

    while True:
        try:
            if use_voice:
                # Vòng lặp voice: ghi âm -> nhận diện -> trả lời
                text = stt.listen_once(duration=5.0)
                if not text:
                    continue
                console.print(f"[bold cyan]{USER_NAME} (giọng nói):[/bold cyan] {text}")
                if text.lower().strip() in ['exit', 'quit', 'thoát']:
                    console.print(f"[bold magenta]❤️  {CHARACTER_NAME}:[/bold magenta] Hẹn gặp lại... Đừng quên tôi nhé.")
                    break
                # Loc theo tu khoa danh thuc (neu co set trong .env)
                if WAKE_PHRASE and WAKE_PHRASE.lower() not in text.lower():
                    console.print("[dim](Bỏ qua — không có từ khoá đánh thức)[/dim]")
                    continue
                respond(text)
            else:
                # Vòng lặp text: gõ chữ
                user_input = Prompt.ask(f"[bold cyan]{USER_NAME}[/bold cyan]").strip()

                # Kiểm tra lệnh thoát
                if user_input.lower() in ['exit', 'quit', 'thoát']:
                    console.print(f"[bold magenta]❤️  {CHARACTER_NAME}:[/bold magenta] Hẹn gặp lại... Đừng quên tôi nhé.")
                    break

                if not user_input:
                    continue

                respond(user_input)

        except KeyboardInterrupt:
            console.print("\n[red]Đã dừng chương trình.[/red]")
            break
        except Exception as e:
            console.print(f"[red]Đã xảy ra lỗi: {e}[/red]")


if __name__ == "__main__":
    main()
