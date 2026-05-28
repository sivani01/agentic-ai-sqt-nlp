--
-- PostgreSQL database dump
--

\restrict p756Q2NG6mPKEq7ZNRfBMFOSd6gC4K6CXTtUfpisnWfA5yDG4ih4HtVVbFJy2Eq

-- Dumped from database version 18.1 (Debian 18.1-1.pgdg13+2)
-- Dumped by pg_dump version 18.1 (Debian 18.1-1.pgdg13+2)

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

--
-- Name: uuid-ossp; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS "uuid-ossp" WITH SCHEMA public;


--
-- Name: EXTENSION "uuid-ossp"; Type: COMMENT; Schema: -; Owner: 
--

COMMENT ON EXTENSION "uuid-ossp" IS 'generate universally unique identifiers (UUIDs)';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: address; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.address (
    id integer NOT NULL,
    client_name text NOT NULL,
    address_line text NOT NULL,
    zipcode text NOT NULL
);


ALTER TABLE public.address OWNER TO postgres;

--
-- Name: address_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.address_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.address_id_seq OWNER TO postgres;

--
-- Name: address_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.address_id_seq OWNED BY public.address.id;


--
-- Name: query_templates; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.query_templates (
    id uuid DEFAULT public.uuid_generate_v4() NOT NULL,
    name text NOT NULL,
    description text,
    sql_template text NOT NULL,
    parameters jsonb NOT NULL,
    sample_phrases jsonb,
    created_at timestamp with time zone DEFAULT now(),
    intent_keywords jsonb DEFAULT '[]'::jsonb,
    columns jsonb DEFAULT '[]'::jsonb
);


ALTER TABLE public.query_templates OWNER TO postgres;

--
-- Name: address id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.address ALTER COLUMN id SET DEFAULT nextval('public.address_id_seq'::regclass);


--
-- Data for Name: address; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.address (id, client_name, address_line, zipcode) FROM stdin;
1	Pravin	123 Main Street, Pune	411001
3	Akash	456 MG Road, Mumbai	400001
4	Maya	789 Park Lane, Delhi	110001
5	Priya	12 Church Street, Bangalore	560001
6	Rohit	34 Riverside Drive, Nashik	422001
7	Aman	56 Lake View, Kolkata	700001
8	Sunita	78 Hilltop Road, Jaipur	302001
9	Deepak	90 Sea View, Goa	403001
\.


--
-- Data for Name: query_templates; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.query_templates (id, name, description, sql_template, parameters, sample_phrases, created_at, intent_keywords, columns) FROM stdin;
6f8a9b1f-984c-49f6-b2a0-224d1d4ba600	get_address_by_name	Fetch address for a given client	SELECT client_name, address_line, zipcode FROM address WHERE client_name ILIKE :name	["name"]	["give me address of {name}", "where does {name} live"]	2025-12-05 07:03:50.834923+00	["address", "location", "where", "live", "lives", "addr", "location", "cha address"]	["client_name", "address_line", "zipcode"]
3350dff1-780d-45c8-9ad7-844d9219b1c4	get_zipcode_by_name	Fetch only zipcode/pincode of a client by name	SELECT zipcode FROM address WHERE client_name ILIKE :name	["name"]	["zipcode of {name}", "{name} zipcode", "pincode of {name}", "postal code for {name}", "what is {name}'s pin code", "tell me pincode of {name}", "{name} cha pincode"]	2025-12-05 10:37:32.316515+00	["zipcode", "pincode", "pin", "postal", "postal code", "pin code"]	["zipcode", "client_name"]
3f655b15-e02f-4c95-995d-0be725d64143	get_city_by_name	Extract city from address of client by name	SELECT SPLIT_PART(address_line, ',', -1) AS city FROM address WHERE client_name ILIKE :name	["name"]	["city of {name}", "{name} city", "which city does {name} live in", "what is the city for {name}", "{name} stays in which city", "{name} cha shehar"]	2025-12-05 10:37:32.317706+00	["city", "town", "shehar", "city of", "which city"]	["client_name", "address_line"]
b682a334-c05d-4b75-8a00-512c05d87862	get_all_clients	List all clients with address and zipcode	SELECT client_name, address_line, zipcode FROM address	[]	["list all clients", "show all clients", "get all customers", "show all addresses", "display all records", "all client data"]	2025-12-05 10:37:32.317956+00	["list", "all", "show all", "display", "get all"]	["client_name", "address_line", "zipcode"]
542c1206-d593-486a-94af-67c39c3d3d37	get_clients_by_city	Get all clients living in a specific city	SELECT client_name, address_line, zipcode FROM address WHERE address_line ILIKE :city	["city"]	["clients in {city}", "people living in {city}", "users from {city}", "addresses in {city}", "show all clients in {city}", "{city} customers", "{city} madhle lok"]	2025-12-05 10:37:32.318215+00	["clients in", "people in", "addresses in", "from", "in"]	["client_name", "address_line", "zipcode"]
9c389405-c626-493d-b627-0d076e3a8aa1	search_client_by_partial_name	Search client using partial name match	SELECT DISTINCT client_name, address_line, zipcode FROM address WHERE client_name ILIKE :name ORDER BY client_name	["name"]	["search client {name}", "find client starting with {name}", "clients beginning with {name}", "match name {name}", "{name} pasun suru hote"]	2025-12-05 10:37:32.318557+00	["search", "find", "starting with", "starts with", "begin", "match name"]	["client_name", "address_line", "zipcode"]
\.


--
-- Name: address_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.address_id_seq', 9, true);


--
-- Name: address address_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.address
    ADD CONSTRAINT address_pkey PRIMARY KEY (id);


--
-- Name: query_templates query_templates_name_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.query_templates
    ADD CONSTRAINT query_templates_name_key UNIQUE (name);


--
-- Name: query_templates query_templates_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.query_templates
    ADD CONSTRAINT query_templates_pkey PRIMARY KEY (id);


--
-- PostgreSQL database dump complete
--

\unrestrict p756Q2NG6mPKEq7ZNRfBMFOSd6gC4K6CXTtUfpisnWfA5yDG4ih4HtVVbFJy2Eq

