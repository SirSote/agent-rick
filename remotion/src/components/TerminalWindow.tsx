import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS, FONTS } from "../styles";
import { layoutFor } from "../layout";
import type { Scene } from "./SceneOverlays";

interface Word {
  text: string;
  start: number;
  end: number;
}

const HOST = "sirsote@OurFather";

type Pack = { banner: string[]; boot: string[]; session?: string[] };

function boxBanner(title: string): string[] {
  const t = title.toUpperCase().slice(0, 34);
  const pad = t.length >= 34 ? t : ` ${t} `.padEnd(36, " ").slice(0, 36);
  return [
    "  ╔══════════════════════════════════════╗",
    `  ║${pad}║`,
    "  ║              LAB  /  v1.0            ║",
    "  ╚══════════════════════════════════════╝",
    "  Kali GNU/Linux Rolling  —  tty1",
  ];
}

const LAB_BOOT: Record<string, { title: string; boot: string[]; session?: string[] }> = {
  "02-deleted": {
    title: "DELETE  !=  GONE",
    boot: [
      "$ whoami",
      "sirsote",
      "$ ls ~/phone/DCIM/",
      "IMG_1042.HEIC  IMG_1043.HEIC  IMG_1044.HEIC",
      "$ rm ~/phone/DCIM/IMG_1042.HEIC",
      "$ ls ~/phone/DCIM/",
      "IMG_1043.HEIC  IMG_1044.HEIC",
      "$ ls ~/phone/Recently\\ Deleted/",
      "IMG_1042.HEIC",
      "$ echo status=hidden",
      "status=hidden",
    ],
    session: [
      "$ stat ~/phone/Recently\\ Deleted/IMG_1042.HEIC",
      "Size: 2.4M   still on disk",
      "$ echo overwrite?",
      "not yet",
      "$ du -h ~/phone/DCIM ~/phone/Recently\\ Deleted",
      "18M    DCIM",
      "2.4M   Recently Deleted",
      "$ cat /opt/lab/TAKEAWAY",
      "delete = hide. archive = forever",
    ],
  },
  "01-incognito": {
    title: "INCOGNITO  !=  INVISIBLE",
    boot: [
      "$ cat ~/phone/chrome.txt",
      "window     Incognito",
      "history    off",
      "$ nmcli -t con show --active",
      "cafe-guest:wifi",
      "$ echo roommate",
      "cannot open your tabs later",
      "$ echo cafe-wifi",
      "still sees the visit",
    ],
    session: [
      "$ ss -tnp | grep chrome",
      "ESTAB  10.0.4.22:443     157.240.x.x:443",
      "$ ls ~/phone/History",
      "(empty — tab forgotten)",
      "$ ping -c 1 cafe-guest",
      "64 bytes from 10.0.4.1  ttl=64",
      "$ echo 'history=off  !=  wifi=off'",
      "history=off  !=  wifi=off",
      "$ cat /opt/lab/TAKEAWAY",
      "roommate: no    cafe: yes",
    ],
  },
  "13-cilocks": {
    title: "MENU  !=  UNLOCK",
    boot: [
      "$ whoami",
      "sirsote",
      "$ cat NOTICE.txt",
      "cable     yes",
      "debugging must already be ON",
      "charge-only + lock = no",
      "$ echo myth",
      "green menu  !=  magic key",
    ],
  },
  "01-uname": {
    title: "UNAME LEAK LAB",
    boot: [
      "$ whoami",
      "sirsote",
      "$ uname -a",
      "Linux OurFather 6.8.0-kali-amd64 #1 SMP PREEMPT_DYNAMIC x86_64 GNU/Linux",
      "$ echo kernel=$(uname -r)",
      "kernel=6.8.0-kali-amd64",
      "$ echo host=$(uname -n)",
      "host=OurFather",
      "$ echo arch=$(uname -m)",
      "arch=x86_64",
    ],
  },
  "02-commands": {
    title: "FIVE COMMAND LAB",
    boot: ["$ whoami", "$ uname -a", "$ ls -la", "$ curl -I https://sirsote.com", "$ ss -tulpn"],
  },
  "03-curl": {
    title: "CURL HEADER LAB",
    boot: [
      "$ curl -I https://sirsote.com",
      "HTTP/2 200",
      "server: nginx",
      "cache-control: max-age=31536000",
      "strict-transport-security: max-age=31536000",
    ],
  },
  "04-cache": {
    title: "BROWSER CACHE LAB",
    boot: [
      "$ curl -I https://sirsote.com",
      "cache-control: max-age=31536000",
      "$ ls ~/.cache/sirsote/",
      "app.js  fonts.woff2  hero.png",
    ],
  },
  "05-myth": {
    title: "MYTH BUST LAB",
    boot: ["$ jobs --real", "tickets  logs  coffee", "$ jobs --movie", "hoodie  neon  LARP"],
  },
  "06-redact": {
    title: "REDACT BEFORE POST",
    boot: [
      "$ # blur before you tweet",
      "IPs  ~/.ssh  tokens  cookies  email",
      "$ # whoami = ok ;  cat .env = no",
    ],
  },
  "07-kali": {
    title: "KALI VS UBUNTU",
    boot: ["$ echo toolbox", "kali    pentest tools", "$ echo house", "ubuntu  daily driver"],
  },
  "08-soc": {
    title: "SOC SHIFT LAB",
    boot: ["$ queue", "alert → triage → notes → escalate", "$ most", "false positive + evidence"],
  },
  "09-homelab": {
    title: "BUDGET LAB",
    boot: ["$ need", "old laptop + hypervisor + isolation", "$ skip", "rack  RGB  $2000 cart"],
  },
  "10-hacking": {
    title: "SCOPE FIRST LAB",
    boot: ["$ if [ -z \"$SCOPE\" ]; then", "  echo crime; exit 1", "fi", "$ # curiosity is not consent"],
  },
};

const PACKS: Record<string, Pack> = {
  jpeg: {
    banner: [
      "  ╔══════════════════════════════════════╗",
      "  ║     J P E G   C O M P R E S S I O N  ║",
      "  ║           L A B   /   v0.9           ║",
      "  ╚══════════════════════════════════════╝",
      "  Kali GNU/Linux Rolling  —  tty1",
    ],
    boot: [
      "$ whoami",
      "sirsote",
      "$ uname -a",
      "Linux OurFather 6.8.0-kali x86_64 GNU/Linux",
      "$ sudo apt install jpeg-pipeline -y",
      "[sudo] password for sirsote: ********",
      "Get:1 http://http.kali.org/kali libjpeg64 [312 kB]",
      "Get:2 http://http.kali.org/kali libturbojpeg [1,204 kB]",
      "Fetched 1,516 kB in 0.4s",
      "Setting up jpeg-pipeline (1.0-1) ...",
    ],
  },
  cache: {
    banner: [
      "  ╔══════════════════════════════════════╗",
      "  ║        B R O W S E R   C A C H E     ║",
      "  ║           L A B   /   v0.9           ║",
      "  ╚══════════════════════════════════════╝",
      "  Kali GNU/Linux Rolling  —  tty1",
    ],
    boot: [
      "$ whoami",
      "sirsote",
      "$ uname -a",
      "Linux OurFather 6.8.0-kali x86_64 GNU/Linux",
      "$ curl -I https://sirsote.com",
      "HTTP/2 200",
      "cache-control: max-age=31536000",
      "$ wget -q --show-progress https://sirsote.com/app.js",
      "app.js            100%[==========>]  412k",
      "$ ls ~/.cache/sirsote/",
      "app.js  fonts.woff2  hero.png",
    ],
  },
};

function topicFrom(words: Word[], scenes: Scene[]): keyof typeof PACKS {
  const blob = [
    words.map((w) => w.text).join(" "),
    scenes.map((s) => `${s.type} ${JSON.stringify(s.data)}`).join(" "),
  ]
    .join(" ")
    .toLowerCase();
  if (/\bcache\b|download|browser/.test(blob)) return "cache";
  return "jpeg";
}

function sentencesFromWords(words: Word[]) {
  const out: { start: number; end: number; words: Word[] }[] = [];
  let buf: Word[] = [];
  const flush = () => {
    if (!buf.length) return;
    out.push({ start: buf[0].start, end: buf[buf.length - 1].end, words: buf });
    buf = [];
  };
  for (const w of words) {
    if (buf.length && w.start - buf[buf.length - 1].end > 0.55) flush();
    buf.push(w);
    if (/[.!?]$/.test(w.text) || buf.length >= 8) flush();
  }
  flush();
  return out;
}

function sceneDump(scene: Scene, topic: string): string[] {
  if (scene.type === "steps") {
    const items = scene.data.items || [];
    if (topic === "02-deleted") {
      return [
        "$ python3 trash.py --why",
        ...items.map((item, i) => `${String(i + 1).padStart(2, "0")}  ${item}`),
        "result  hidden, not erased",
      ];
    }
    if (topic === "01-incognito") {
      return [
        "$ cat ~/phone/NOTE.txt",
        ...items.map((item, i) => `${String(i + 1).padStart(2, "0")}  ${item}`),
        "phone   history=off",
        "cafe    still=on",
      ];
    }
    if (topic === "01-uname") {
      const keys = ["sysname", "nodename", "release", "machine", "version"];
      return [
        "$ python3 parse_uname.py",
        ...items.map((item, i) => {
          const k = (keys[i] || `f${i}`).padEnd(10);
          return `${String(i).padStart(2, "0")}  ${k}${item}`;
        }),
        "status  fingerprint",
      ];
    }
    if (topic === "13-cilocks") {
      return [
        "$ check --lab",
        ...items.map((item, i) => `${String(i + 1).padStart(2, "0")}  ${item}`),
        "result  menu is not a key",
      ];
    }
    return ["$ lab --steps", ...items.map((item, i) => `${String(i + 1).padStart(2, "0")}  ${item}`)];
  }
  if (scene.type === "compare") {
    const left = scene.data.left;
    const right = scene.data.right;
    if (topic === "02-deleted") {
      return [
        "$ diff --side roll.txt backups.txt",
        "roll      empty",
        "backups   still there",
        "result    archive is forever",
      ];
    }
    if (topic === "01-incognito") {
      return [
        "$ cat ~/phone/NOTE.txt",
        "phone   tab gone",
        "cafe    visit logged",
        "result  roommate no, wifi yes",
      ];
    }
    if (topic === "01-uname") {
      return [
        "$ diff lab-notes.txt ticket.md",
        "< Linux OurFather 6.8.0-kali-amd64",
        "> Linux [redacted] [redacted]",
        "keep  full dump local",
      ];
    }
    if (left || right) {
      return [
        "$ diff --side",
        `${left?.label || "A"}    ${left?.value || ""}`.trim(),
        `${right?.label || "B"}    ${right?.value || ""}`.trim(),
      ];
    }
    return [
      "$ du -h RAW.jpg JPEG.jpg",
      "25M    RAW.jpg",
      "2.0M   JPEG.jpg",
      "ratio  12.5x smaller",
    ];
  }
  if (scene.type === "diagram") {
    const nodes = scene.data.nodes || [];
    if (topic === "02-deleted") {
      return [
        "$ trace --path delete",
        nodes.join(" → ") || "camera roll → trash → the cloud",
        "status   still on disk",
      ];
    }
    if (topic === "01-incognito") {
      return [
        "$ trace --path visit",
        nodes.join(" → ") || "you tap → cafe wifi → the site",
        "status   left your phone",
      ];
    }
    if (topic === "01-uname") {
      return [
        "$ strace -e write uname -a 2>&1 | tail -3",
        'write(1, "Linux OurFather 6.8.0...", 52)',
        "+++ exited with 0 +++",
        "# stdout left the box",
      ];
    }
    if (topic.includes("cache") || nodes.some((n) => /cache|browser|curl|header/i.test(n))) {
      return ["$ trace --path", nodes.join(" → ") || "Browser → Cache → Instant page", "status   OK"];
    }
    if (nodes.length) return ["$ trace --path", nodes.join(" → "), "status   OK"];
    return ["$ jpegctl --blocks", "grid     8x8 DCT tiles", "status   OK"];
  }
  if (scene.type === "counter") {
    const n = scene.data.to ?? 90;
    const suffix = scene.data.suffix || "";
    return ["$ metric", `value    ${n}${suffix}`, "status   OK"];
  }
  if (scene.type === "note") {
    return [`$ # ${scene.data.text || ""}`];
  }
  if (scene.type === "payoff") {
    return ["$ cat /opt/lab/TAKEAWAY", scene.data.text || "follow the build."];
  }
  return [];
}

export const TerminalWindow: React.FC<{ words: Word[]; scenes: Scene[]; labKey?: string }> = ({
  words,
  scenes,
  labKey = "",
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const L = layoutFor(width, height);
  const t = frame / fps;
  const cursorOn = Math.floor(frame / 8) % 2 === 0;
  const topic = (labKey && LAB_BOOT[labKey] ? labKey : topicFrom(words, scenes)) as string;
  const spec = LAB_BOOT[labKey];
  const pack: Pack = spec
    ? { banner: boxBanner(spec.title), boot: spec.boot, session: spec.session }
    : PACKS[topicFrom(words, scenes)];
  const sents = sentencesFromWords(words);

  const rows: { at: number; text: string; live?: boolean }[] = [];
  pack.banner.forEach((line, i) => rows.push({ at: i * 0.08, text: line }));
  pack.boot.forEach((line, i) => rows.push({ at: 0.5 + i * 0.16, text: line }));

  const voStart = words[0]?.start ?? 0;
  const logoAt = scenes.find((s) => s.type === "logo")?.trigger_time;
  const voEnd = logoAt ?? words[words.length - 1]?.end ?? voStart + 24;
  const bootEnd = 0.5 + pack.boot.length * 0.16;
  const session = pack.session || [];
  const span = Math.max(6, voEnd - Math.max(bootEnd, voStart) - 0.4);
  session.forEach((line, i) => {
    const at = bootEnd + 0.2 + (i * span) / Math.max(session.length, 1);
    rows.push({ at, text: line });
  });

  sents.forEach((s) => {
    const spoken = s.words.filter((w) => t >= w.start).map((w) => w.text);
    const done = t > s.end + 0.05;
    if (spoken.length === 0 && t < s.start) return;
    rows.push({
      at: s.start,
      text: `$ ${spoken.join(" ")}`,
      live: !done,
    });
  });

  scenes
    .filter((s) => s.type !== "title" && s.type !== "logo")
    .forEach((s) => {
      sceneDump(s, topic).forEach((line, i) => rows.push({ at: s.trigger_time + i * 0.12, text: line }));
    });

  const visible = rows.filter((r) => t >= r.at).sort((a, b) => a.at - b.at);
  const live = visible.filter((r) => r.live).pop();
  const history = visible.filter((r) => !r.live);
  const show = [...history.slice(-16), ...(live ? [live] : [])];
  if (!live) {
    show.push({ at: t, text: "$ ", live: true });
  }

  const bottomClear = L.FACE.bottom + L.FACE.size - L.FACE.overlap;

  return (
    <div
      style={{
        position: "absolute",
        top: L.terminalTop,
        left: L.SAFE.side - 8,
        right: L.SAFE.side - 8,
        bottom: bottomClear,
        zIndex: 4,
        display: "flex",
        flexDirection: "column",
        background: "#0b1016",
        border: `1px solid ${COLORS.primary}55`,
        boxShadow: `0 0 40px ${COLORS.bgGlow}`,
        overflow: "hidden",
      }}
    >
      <div
        style={{
          height: L.titleBarH,
          flexShrink: 0,
          background: "#121820",
          borderBottom: "1px solid #1c2430",
          display: "flex",
          alignItems: "center",
          padding: "0 14px",
          gap: 8,
        }}
      >
        <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#ff5f56" }} />
        <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#ffbd2e" }} />
        <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#27c93f" }} />
        <span
          style={{
            flex: 1,
            textAlign: "center",
            fontFamily: FONTS.mono,
            fontSize: 16,
            color: COLORS.primary,
            letterSpacing: "0.02em",
          }}
        >
          {HOST}: ~
        </span>
      </div>
      <div
        style={{
          flex: 1,
          padding: "18px 20px 12px",
          fontFamily: FONTS.mono,
          fontSize: L.termFont,
          lineHeight: `${L.termLine}px`,
          color: COLORS.primary,
          overflow: "hidden",
          display: "flex",
          flexDirection: "column",
          justifyContent: "flex-start",
          whiteSpace: "pre",
        }}
      >
        {show.map((row, i) => (
          <div key={`${row.at}-${i}`} style={{ opacity: row.text.startsWith("  ") ? 0.9 : 1 }}>
            {row.text}
            {row.live ? (
              <span
                style={{
                  display: "inline-block",
                  width: 14,
                  height: 28,
                  background: COLORS.primary,
                  marginLeft: 4,
                  verticalAlign: "middle",
                  opacity: cursorOn ? 1 : 0.12,
                }}
              />
            ) : null}
          </div>
        ))}
      </div>
    </div>
  );
};
