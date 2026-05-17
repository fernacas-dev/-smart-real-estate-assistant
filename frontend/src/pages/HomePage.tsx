import { ChatWindow } from "../components/ChatWindow";
import { Sidebar } from "../components/Sidebar";

export function HomePage() {
  return (
    <main className="min-h-screen px-4 py-6 md:px-6 lg:px-8">
      <div className="mx-auto grid min-h-[calc(100vh-3rem)] max-w-7xl gap-6 lg:grid-cols-[380px_minmax(0,1fr)]">
        <Sidebar />
        <ChatWindow />
      </div>
    </main>
  );
}
