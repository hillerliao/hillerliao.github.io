import { getCollection, type CollectionEntry } from 'astro:content';

export type Post = CollectionEntry<'posts'>;
export type ColumnKey = 'ai' | 'family' | 'dad';

export const COLUMNS: Record<ColumnKey, { name: string; path: string; color: string; blurb: string; intro: string }> = {
  ai: {
    name: 'AI 进家门',
    path: '/columns/ai/',
    color: 'var(--red)',
    blurb: 'Agent 实战、自动化和踩坑记录。能跑起来的才写，跑不通的也写清楚卡在哪。',
    intro: '把 AI Agent 放进真实生活里干活：接管软件、跑自动化、盯消息。这里没有工具测评，只有自己家里真正在跑的东西，和翻车之后怎么收拾。',
  },
  family: {
    name: '家庭账房',
    path: '/columns/family/',
    color: 'var(--green)',
    blurb: '理财、记账、资产配置的真实复盘。写自己家的账和教训。',
    intro: '一个家庭的钱怎么管：账户、盈亏、资产配置和那些交过学费的教训。这里只写自己家的账和交过的学费。',
  },
  dad: {
    name: '奶爸实验室',
    path: '/columns/dad/',
    color: 'var(--blue)',
    blurb: '育儿、英语启蒙、陪孩子读历史。尊重孩子的节奏，只和过去的自己比。',
    intro: '陪孩子长大的实验记录：英语启蒙、古诗、阅读，还有 AI 怎么帮忙又不添乱。不和别人家的孩子比，只看自家娃的节奏。',
  },
};

export async function getPosts(): Promise<Post[]> {
  const posts = await getCollection('posts', ({ data }) => !data.draft);
  return posts.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf());
}

export function postUrl(post: Post): string {
  return `/posts/${post.id}/`;
}

export function formatDate(date: Date): string {
  return date.toISOString().slice(0, 10);
}

export function columnName(post: Post): string {
  return post.data.column ? COLUMNS[post.data.column].name : '旧档案';
}
