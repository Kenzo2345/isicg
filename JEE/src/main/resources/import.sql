CREATE TABLE Pokemon (
                         id BIGINT AUTO_INCREMENT PRIMARY KEY,
                         nom VARCHAR(255),
                         description VARCHAR(255),
                         miseAPrix INT,
                         valeurReelle INT
);
INSERT INTO Pokemon (nom, description, miseAPrix, valeurReelle) VALUES
                                                                    ('Pikachu', 'Un Pokémon électrique rapide.', 700, 1000),
                                                                    ('Bulbizarre', 'Un Pokémon plante/poison.', 500, 800);
