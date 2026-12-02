import fs from "fs"
import path from "path"
import matter from "gray-matter"

const postsDirectory = path.join(process.cwd(), "content/blog")

export interface PostMeta {
  slug: string
  title: string
  date: string
  tags: string[]
  excerpt: string
  readingTime: number
}

export interface Post extends PostMeta {
  content: string
}

/** Frontmatter titles were sometimes written with a leading "# ". */
function cleanTitle(title: unknown, fallback: string) {
  if (typeof title !== "string") return fallback
  return title.replace(/^#\s*/, "").trim() || fallback
}

/** First real paragraph of the body, stripped of markdown, for meta/OG descriptions. */
function buildExcerpt(content: string, limit = 180) {
  const text = content
    .replace(/^---[\s\S]*?---/, "")
    .replace(/```[\s\S]*?```/g, "")
    .replace(/^#{1,6}\s+.*$/gm, "")
    .replace(/!\[[^\]]*\]\([^)]*\)/g, "")
    .replace(/\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/[*_`>#-]/g, "")
    .replace(/\s+/g, " ")
    .trim()

  if (text.length <= limit) return text
  return text.slice(0, text.lastIndexOf(" ", limit)).trimEnd() + "…"
}

function countWords(content: string) {
  return content.trim().split(/\s+/).filter(Boolean).length
}

function toMeta(slug: string, data: Record<string, unknown>, content: string): PostMeta {
  return {
    slug,
    title: cleanTitle(data.title, slug),
    date: typeof data.date === "string" ? data.date : "",
    tags: Array.isArray(data.tags) ? data.tags.map(String) : [],
    excerpt: typeof data.excerpt === "string" ? data.excerpt : buildExcerpt(content),
    readingTime: Math.max(1, Math.ceil(countWords(content) / 200)),
  }
}

export function getSortedPostsData(): PostMeta[] {
  try {
    return fs
      .readdirSync(postsDirectory)
      .filter((fileName) => fileName.endsWith(".md"))
      .map((fileName) => {
        const slug = fileName.replace(/\.md$/, "")
        const fileContents = fs.readFileSync(path.join(postsDirectory, fileName), "utf8")
        const { data, content } = matter(fileContents)
        return toMeta(slug, data, content)
      })
      .sort((a, b) => (a.date === b.date ? a.slug.localeCompare(b.slug) : a.date < b.date ? 1 : -1))
  } catch (error) {
    console.error("Error reading posts:", error)
    return []
  }
}

export function getPostData(slug: string): Post | null {
  try {
    const fileContents = fs.readFileSync(path.join(postsDirectory, `${slug}.md`), "utf8")
    const { data, content } = matter(fileContents)
    return { ...toMeta(slug, data, content), content }
  } catch (error) {
    console.error("Error reading post:", error)
    return null
  }
}

/** Newer and older neighbours of a post, for the prev/next links under a write-up. */
export function getAdjacentPosts(slug: string): { newer: PostMeta | null; older: PostMeta | null } {
  const posts = getSortedPostsData()
  const index = posts.findIndex((p) => p.slug === slug)
  if (index === -1) return { newer: null, older: null }
  return {
    newer: index > 0 ? posts[index - 1] : null,
    older: index < posts.length - 1 ? posts[index + 1] : null,
  }
}

/**
 * Canonical CTF challenge categories, in display order. Posts keep all their
 * tags; only these category tags are offered as write-up filter chips.
 */
const CATEGORY_TAGS = [
  "pwn",
  "reverse",
  "crypto",
  "web",
  "forensics",
  "misc",
  "osint",
  "hardware",
  "blockchain",
  "ai",
] as const

/** Filter chips for the write-up list: only the challenge-type categories that actually appear. */
export function getAllTags(): string[] {
  const present = new Set<string>()
  for (const post of getSortedPostsData()) {
    for (const tag of post.tags) present.add(tag)
  }
  return CATEGORY_TAGS.filter((tag) => present.has(tag))
}
