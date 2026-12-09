/** Tiny markdown renderer for lesson bodies and tutor replies.
 * Supports ## / ### headers, - lists, **bold**, paragraphs, and
 * fenced code blocks (``` ... ```) for packet diagrams and commands. */

function Inline({ text }: { text: string }) {
  const parts = text.split(/(\*\*[^*]+\*\*)/g).map((chunk, j) => {
    if (chunk.startsWith("**") && chunk.endsWith("**") && chunk.length > 4) {
      return <strong key={j}>{chunk.slice(2, -2)}</strong>;
    }
    return <span key={j}>{chunk}</span>;
  });
  return <>{parts}</>;
}

function Block({ text }: { text: string }) {
  const lines = text.split("\n");
  const out: React.ReactNode[] = [];
  let list: string[] = [];
  const flush = () => {
    if (list.length > 0) {
      const items = list;
      list = [];
      out.push(
        <ul key={`u${out.length}`} className="mt-2 list-inside list-disc">
          {items.map((item, k) => (
            <li key={k}>
              <Inline text={item} />
            </li>
          ))}
        </ul>,
      );
    }
  };
  lines.forEach((ln) => {
    if (ln.startsWith("### ")) {
      flush();
      out.push(
        <h4 key={`h${out.length}`} className="mt-3 text-base font-semibold">
          {ln.slice(4)}
        </h4>,
      );
    } else if (ln.startsWith("## ")) {
      flush();
      out.push(
        <h3 key={`h${out.length}`} className="mt-4 text-lg font-semibold">
          {ln.slice(3)}
        </h3>,
      );
    } else if (ln.startsWith("- ")) {
      list.push(ln.slice(2));
    } else if (ln.trim() === "") {
      flush();
    } else {
      flush();
      out.push(
        <p key={`p${out.length}`} className="mt-2">
          <Inline text={ln} />
        </p>,
      );
    }
  });
  flush();
  return <>{out}</>;
}

export default function Markdown({ text }: { text: string }) {
  const parts = text.split("```");
  return (
    <>
      {parts.map((part, i) =>
        i % 2 === 1 ? (
          <pre
            key={i}
            className="mt-2 overflow-x-auto rounded-md bg-slate-950 p-3 font-mono text-[13px] leading-relaxed text-slate-100 dark:bg-black"
          >
            {part.replace(/^\n/, "").replace(/\n$/, "")}
          </pre>
        ) : (
          <span key={i}>
            {part.split("\n\n").map((block, j) => (
              <Block key={j} text={block} />
            ))}
          </span>
        ),
      )}
    </>
  );
}
