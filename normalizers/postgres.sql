-- PostgreSQL 18 UTF8 reference. No country-specific substitutions or fuzzy matching.
-- pg_unicode_fast supplies Unicode full case mapping; verify shared vectors when upgrading.
-- National phone parsing requires the shared libphonenumber helper before ingestion.
CREATE SCHEMA IF NOT EXISTS oc_normalizers;
CREATE OR REPLACE FUNCTION oc_normalizers.whitespace(value text) RETURNS text
LANGUAGE sql IMMUTABLE STRICT PARALLEL SAFE AS $$
 SELECT btrim(regexp_replace(translate(value,
   U&'\0009\000A\000B\000C\000D\0085\00A0\1680\2000\2001\2002\2003\2004\2005\2006\2007\2008\2009\200A\2028\2029\202F\205F\3000',
   repeat(' ',24)), ' +',' ','g'))
$$;
CREATE OR REPLACE FUNCTION oc_normalizers.address_v2(value text) RETURNS text
LANGUAGE sql IMMUTABLE STRICT PARALLEL SAFE AS $$
 SELECT CASE WHEN octet_length(result)<=4096 THEN result ELSE NULL END FROM (
 SELECT CASE WHEN octet_length(value)>4096 OR translate(value,U&'\0001\0002\0003\0004\0005\0006\0007\0008\000E\000F\0010\0011\0012\0013\0014\0015\0016\0017\0018\0019\001A\001B\001C\001D\001E\001F\007F\0080\0081\0082\0083\0084\0086\0087\0088\0089\008A\008B\008C\008D\008E\008F\0090\0091\0092\0093\0094\0095\0096\0097\0098\0099\009A\009B\009C\009D\009E\009F','')<>value THEN NULL ELSE NULLIF(normalize(lower(oc_normalizers.whitespace(normalize(value,NFC)) COLLATE pg_unicode_fast),NFC),'') END AS result) checked
$$;
CREATE OR REPLACE FUNCTION oc_normalizers.email_v1(value text) RETURNS text
LANGUAGE sql IMMUTABLE STRICT PARALLEL SAFE AS $$
 WITH candidate AS (SELECT lower(normalize(btrim(value,U&'\0009\000A\000B\000C\000D\0085\00A0\1680\2000\2001\2002\2003\2004\2005\2006\2007\2008\2009\200A\2028\2029\202F\205F\3000\0020'),NFC) COLLATE pg_unicode_fast) AS result)
 SELECT CASE WHEN octet_length(result)<=254 AND length(result)-length(replace(result,'@',''))=1
 AND split_part(result,'@',1)<>'' AND position('.' in split_part(result,'@',2))>0
 AND result COLLATE pg_unicode_fast !~ '[[:space:]]' THEN result ELSE NULL END FROM candidate
$$;
CREATE OR REPLACE FUNCTION oc_normalizers.account_ref_v1(value text,
 alphabet text DEFAULT '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_./',
 letter_case text DEFAULT 'preserve', strip text DEFAULT '', minimum_length integer DEFAULT 1,
 maximum_length integer DEFAULT 128) RETURNS text
LANGUAGE plpgsql IMMUTABLE STRICT PARALLEL SAFE AS $$
DECLARE result text; c text; i integer;
BEGIN
 IF octet_length(alphabet)>128 OR alphabet='' OR alphabet COLLATE "C" ~ '[^!-~]' OR octet_length(strip)>16 OR strip COLLATE "C" ~ '[^ -~]' THEN RETURN NULL; END IF;
 IF octet_length(value)>4096 OR minimum_length<1 OR maximum_length<minimum_length OR maximum_length>256 THEN RETURN NULL; END IF;
 result=normalize(btrim(value,U&'\0009\000A\000B\000C\000D\0085\00A0\1680\2000\2001\2002\2003\2004\2005\2006\2007\2008\2009\200A\2028\2029\202F\205F\3000\0020'),NFC);
 IF length(strip)>0 THEN FOR i IN 1..length(strip) LOOP result=replace(result,substr(strip,i,1),''); END LOOP; END IF;
 IF letter_case='upper' THEN result=translate(result,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ');
 ELSIF letter_case='lower' THEN result=translate(result,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz');
 ELSIF letter_case<>'preserve' THEN RETURN NULL; END IF;
 IF octet_length(result)<minimum_length OR octet_length(result)>maximum_length THEN RETURN NULL; END IF;
 FOR i IN 1..length(result) LOOP c=substr(result,i,1);IF position(c in alphabet)=0 THEN RETURN NULL;END IF;END LOOP;
 RETURN result;
END $$;
