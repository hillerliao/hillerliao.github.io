import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const posts = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/posts' }),
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    updated: z.coerce.date().optional(),
    description: z.string().default(''),
    tags: z.array(z.string()).default([]),
    // ai=AI 进家门 family=家庭账房 dad=奶爸实验室；缺省表示只进旧档案
    column: z.enum(['ai', 'family', 'dad']).optional(),
    legacySlug: z.string().optional(),
    draft: z.boolean().default(false),
  }),
});

export const collections = { posts };
