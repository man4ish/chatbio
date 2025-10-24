DROP TABLE IF EXISTS samples;
DROP TABLE IF EXISTS variants;
DROP TABLE IF EXISTS genes;

CREATE TABLE samples (
  sample_id TEXT PRIMARY KEY,
  subject_id TEXT,
  sample_type TEXT,
  source TEXT
);

CREATE TABLE variants (
  variant_id TEXT PRIMARY KEY,
  sample_id TEXT,
  gene TEXT,
  clinical_significance TEXT
);

CREATE TABLE genes (
  gene TEXT PRIMARY KEY,
  gene_class TEXT
);

INSERT INTO samples VALUES
('S001', 'P001', 'exome', 'blood'),
('S002', 'P002', 'exome', 'saliva'),
('S003', 'P003', 'rna', 'blood');

INSERT INTO genes VALUES
('BRCA1', 'DNA repair'),
('RAD51', 'DNA repair'),
('TP53', 'tumor suppressor');

INSERT INTO variants VALUES
('V001', 'S001', 'BRCA1', 'pathogenic'),
('V002', 'S001', 'RAD51', 'benign'),
('V003', 'S002', 'BRCA1', 'pathogenic'),
('V004', 'S003', 'TP53', 'pathogenic');

