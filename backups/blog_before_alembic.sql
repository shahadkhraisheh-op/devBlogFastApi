--
-- PostgreSQL database dump
--

\restrict S06cARoyttpZMgRvItre0iSeuwseZLX4aLYmCN77Joph8XNASf3XcTkhLJ0qk6P

-- Dumped from database version 17.12 (Debian 17.12-1.pgdg13+1)
-- Dumped by pg_dump version 17.12 (Debian 17.12-1.pgdg13+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: about; Type: TABLE; Schema: public; Owner: blog
--

CREATE TABLE public.about (
    id integer NOT NULL,
    title character varying(120) NOT NULL,
    description text NOT NULL,
    mission text NOT NULL,
    review_note text NOT NULL
);


ALTER TABLE public.about OWNER TO blog;

--
-- Name: about_id_seq; Type: SEQUENCE; Schema: public; Owner: blog
--

CREATE SEQUENCE public.about_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.about_id_seq OWNER TO blog;

--
-- Name: about_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: blog
--

ALTER SEQUENCE public.about_id_seq OWNED BY public.about.id;


--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: blog
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


ALTER TABLE public.alembic_version OWNER TO blog;

--
-- Name: authors; Type: TABLE; Schema: public; Owner: blog
--

CREATE TABLE public.authors (
    id integer NOT NULL,
    name character varying(100) NOT NULL,
    role character varying(100) NOT NULL
);


ALTER TABLE public.authors OWNER TO blog;

--
-- Name: authors_id_seq; Type: SEQUENCE; Schema: public; Owner: blog
--

CREATE SEQUENCE public.authors_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.authors_id_seq OWNER TO blog;

--
-- Name: authors_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: blog
--

ALTER SEQUENCE public.authors_id_seq OWNED BY public.authors.id;


--
-- Name: categories; Type: TABLE; Schema: public; Owner: blog
--

CREATE TABLE public.categories (
    id integer NOT NULL,
    name character varying(50) NOT NULL
);


ALTER TABLE public.categories OWNER TO blog;

--
-- Name: categories_id_seq; Type: SEQUENCE; Schema: public; Owner: blog
--

CREATE SEQUENCE public.categories_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.categories_id_seq OWNER TO blog;

--
-- Name: categories_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: blog
--

ALTER SEQUENCE public.categories_id_seq OWNED BY public.categories.id;


--
-- Name: posts; Type: TABLE; Schema: public; Owner: blog
--

CREATE TABLE public.posts (
    id integer NOT NULL,
    title character varying(120) NOT NULL,
    body text NOT NULL,
    author_id integer NOT NULL,
    category_id integer NOT NULL,
    cover_image text,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.posts OWNER TO blog;

--
-- Name: posts_id_seq; Type: SEQUENCE; Schema: public; Owner: blog
--

CREATE SEQUENCE public.posts_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.posts_id_seq OWNER TO blog;

--
-- Name: posts_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: blog
--

ALTER SEQUENCE public.posts_id_seq OWNED BY public.posts.id;


--
-- Name: about id; Type: DEFAULT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.about ALTER COLUMN id SET DEFAULT nextval('public.about_id_seq'::regclass);


--
-- Name: authors id; Type: DEFAULT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.authors ALTER COLUMN id SET DEFAULT nextval('public.authors_id_seq'::regclass);


--
-- Name: categories id; Type: DEFAULT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.categories ALTER COLUMN id SET DEFAULT nextval('public.categories_id_seq'::regclass);


--
-- Name: posts id; Type: DEFAULT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.posts ALTER COLUMN id SET DEFAULT nextval('public.posts_id_seq'::regclass);


--
-- Data for Name: about; Type: TABLE DATA; Schema: public; Owner: blog
--

COPY public.about (id, title, description, mission, review_note) FROM stdin;
1	About DevBlog	Written by developers, for developers.	To help developers learn and grow.	All articles are reviewed by our team before publication.
\.


--
-- Data for Name: alembic_version; Type: TABLE DATA; Schema: public; Owner: blog
--

COPY public.alembic_version (version_num) FROM stdin;
\.


--
-- Data for Name: authors; Type: TABLE DATA; Schema: public; Owner: blog
--

COPY public.authors (id, name, role) FROM stdin;
1	Emily Johnson	Frontend developer
2	Michael Williams	Full-stack developer
3	Sophia Brown	QA engineer
4	James Davis	Tech lead
\.


--
-- Data for Name: categories; Type: TABLE DATA; Schema: public; Owner: blog
--

COPY public.categories (id, name) FROM stdin;
1	CSS
2	React
3	Testing
4	TypeScript
5	Performance
6	Career
\.


--
-- Data for Name: posts; Type: TABLE DATA; Schema: public; Owner: blog
--

COPY public.posts (id, title, body, author_id, category_id, cover_image, created_at) FROM stdin;
10	uuu	uuu	3	5	https://picsum.photos/seed/devblog-10/800/450	2026-12-13 14:43:12.218057+00
9	llllll	lllllll	2	4	https://picsum.photos/seed/devblog-9/800/450	2026-12-13 14:19:18.950207+00
8	ssssss	fffffffffffffffffffff	1	2	https://picsum.photos/seed/devblog-8/800/450	2026-12-13 14:17:58.637015+00
7	string	string	1	1	string	2026-12-13 14:02:32.456887+00
4	Why I switched to CSS Grid	For years I built every layout with flexbox.	1	1	https://picsum.photos/seed/devblog-1/800/450	2026-12-14 09:00:00+00
2	A beginner's guide to Server Components	Server Components changed how I think about React.	2	2	https://picsum.photos/seed/devblog-2/800/450	2026-12-12 09:00:00+00
5	Learning FastAPI	This is my first FastAPI blog post.	1	2	https://picsum.photos/seed/devblog-19/800/450	2026-12-13 12:25:11.546808+00
6	Learning FastAPI	This is my first FastAPI blog post.	1	2	https://picsum.photos/seed/devblog-19/800/450	2026-12-13 12:25:12.77916+00
11	wwwwww	wwwwwwww	1	1	\N	2026-12-14 13:04:53.950813+00
12	fffff	ffff	3	2	\N	2026-12-14 13:25:16.347577+00
14	ggggg	gggg	1	2	\N	2026-12-14 13:56:41.60953+00
15	Learning SQLAlchemy ORM	Today we learned how to insert records into PostgreSQL using SQLAlchemy and FastAPI.	1	2	\N	2026-12-15 09:16:31.053711+00
16	Learning SQLAlchemy ORM	Today we learned how to insert records into PostgreSQL using SQLAlchemy and FastAPI.	1	2	\N	2026-12-15 09:16:32.743725+00
13	rrr	rrrr	1	1	https://picsum.photos/seed/devblog-13/800/450	2026-12-14 13:53:16.222746+00
48	ffff	ffffff	2	3	https://picsum.photos/id/237/200/300	2026-12-15 10:37:11.382436+00
\.


--
-- Name: about_id_seq; Type: SEQUENCE SET; Schema: public; Owner: blog
--

SELECT pg_catalog.setval('public.about_id_seq', 1, true);


--
-- Name: authors_id_seq; Type: SEQUENCE SET; Schema: public; Owner: blog
--

SELECT pg_catalog.setval('public.authors_id_seq', 4, true);


--
-- Name: categories_id_seq; Type: SEQUENCE SET; Schema: public; Owner: blog
--

SELECT pg_catalog.setval('public.categories_id_seq', 6, true);


--
-- Name: posts_id_seq; Type: SEQUENCE SET; Schema: public; Owner: blog
--

SELECT pg_catalog.setval('public.posts_id_seq', 48, true);


--
-- Name: about about_pkey; Type: CONSTRAINT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.about
    ADD CONSTRAINT about_pkey PRIMARY KEY (id);


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: authors authors_pkey; Type: CONSTRAINT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.authors
    ADD CONSTRAINT authors_pkey PRIMARY KEY (id);


--
-- Name: categories categories_name_key; Type: CONSTRAINT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.categories
    ADD CONSTRAINT categories_name_key UNIQUE (name);


--
-- Name: categories categories_pkey; Type: CONSTRAINT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.categories
    ADD CONSTRAINT categories_pkey PRIMARY KEY (id);


--
-- Name: posts posts_pkey; Type: CONSTRAINT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.posts
    ADD CONSTRAINT posts_pkey PRIMARY KEY (id);


--
-- Name: ix_posts_author_id; Type: INDEX; Schema: public; Owner: blog
--

CREATE INDEX ix_posts_author_id ON public.posts USING btree (author_id);


--
-- Name: ix_posts_category_id; Type: INDEX; Schema: public; Owner: blog
--

CREATE INDEX ix_posts_category_id ON public.posts USING btree (category_id);


--
-- Name: posts posts_author_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.posts
    ADD CONSTRAINT posts_author_id_fkey FOREIGN KEY (author_id) REFERENCES public.authors(id);


--
-- Name: posts posts_category_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: blog
--

ALTER TABLE ONLY public.posts
    ADD CONSTRAINT posts_category_id_fkey FOREIGN KEY (category_id) REFERENCES public.categories(id);


--
-- PostgreSQL database dump complete
--

\unrestrict S06cARoyttpZMgRvItre0iSeuwseZLX4aLYmCN77Joph8XNASf3XcTkhLJ0qk6P

