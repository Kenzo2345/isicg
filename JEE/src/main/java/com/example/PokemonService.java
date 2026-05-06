package com.example;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import jakarta.transaction.Transactional;
import jakarta.json.JsonObject;

import java.util.List;
import java.util.Random;

@ApplicationScoped
public class PokemonService {

    @PersistenceContext
    EntityManager em;

    // Pour appeler PokeAPI
    @Inject
    PokeApiService pokeApiService;

    // ---------------------------
    // Lister tous les Pokémon
    // ---------------------------
    public List<Pokemon> listAll() {
        return em.createQuery("SELECT p FROM Pokemon p", Pokemon.class)
                .getResultList();
    }

    // ---------------------------
    // Trouver un Pokémon par ID
    // ---------------------------
    public Pokemon findById(Long id) {
        return em.find(Pokemon.class, id);
    }

    // ---------------------------
    // Créer un Pokémon "manuel"
    // ---------------------------
    @Transactional
    public Pokemon createPokemon(String nom, String description, double miseAPrix, String apiSource) {
        // calculer la valeur réelle ±40%
        double min = miseAPrix * 0.6;
        double max = miseAPrix * 1.4;
        double valeurReelle = min + (new Random().nextDouble() * (max - min));

        Pokemon p = new Pokemon(nom, description, miseAPrix, valeurReelle, apiSource);
        em.persist(p);
        return p;
    }

    // ---------------------------
    // Supprimer un Pokémon
    // ---------------------------
    @Transactional
    public boolean deletePokemon(Long id) {
        Pokemon p = em.find(Pokemon.class, id);
        if (p != null) {
            em.remove(p);
            return true;
        }
        return false;
    }

    // ---------------------------
    // Mettre à jour la description
    // ---------------------------
    @Transactional
    public Pokemon updatePokemonDescription(Long id, String newDescription) {
        Pokemon p = em.find(Pokemon.class, id);
        if (p != null) {
            p.setDescription(newDescription);
        }
        return p;
    }

    // ---------------------------
    // Entraîner un Pokémon
    // ---------------------------
    @Transactional
    public Pokemon trainPokemon(Long id, double percentageIncrease) {
        Pokemon p = em.find(Pokemon.class, id);
        if (p != null) {
            double newVal = p.getValeurReelle() * (1 + percentageIncrease / 100.0);
            p.setValeurReelle(newVal);
        }
        return p;
    }

    // ---------------------------
    // Créer depuis PokeAPI
    // ---------------------------
    @Transactional
    public Pokemon createPokemonFromPokeapi(String pokeName) {
        JsonObject data = pokeApiService.fetchPokemonByName(pokeName);
        if (data == null) {
            throw new IllegalStateException("Impossible de récupérer " + pokeName + " depuis PokeAPI");
        }
        // ex: on prend le(s) type(s)
        String description = "Types: " + data.getJsonArray("types").toString();
        double miseAPrix = 500.0; // ex arbitraire

        // calculer la valeur réelle ±40%
        double min = miseAPrix * 0.6;
        double max = miseAPrix * 1.4;
        double valeurReelle = min + (new Random().nextDouble() * (max - min));

        Pokemon p = new Pokemon(pokeName, description, miseAPrix, valeurReelle,
                "https://pokeapi.co/api/v2/pokemon/" + pokeName);
        em.persist(p);
        return p;
    }

    // ---------------------------
    // Récupérer un Pokémon aléatoire (id 1-718)
    // ---------------------------
    @Transactional
    public Pokemon findRandomPokemon() {
        int randomId = 1 + new Random().nextInt(718);
        // Soit on appelle PokeAPI direct
        String name = "pokemon_" + randomId;
        return createPokemonFromPokeapi(String.valueOf(randomId));
    }

    // ---------------------------
    // Filtrer par type
    // (il faut que l'entité Pokemon stocke un champ "type" si tu veux faire ce tri)
    // ---------------------------
    public List<Pokemon> findByType(String type) {
        // Hypothèse: champ "typePrincipal" dans l'entité Pokemon
        return em.createQuery("SELECT p FROM Pokemon p WHERE LOWER(p.typePrincipal) = :t", Pokemon.class)
                .setParameter("t", type.toLowerCase())
                .getResultList();
    }

    // ---------------------------
    // Top 5 Pokémon les plus chers
    // ---------------------------
    public List<Pokemon> findTop5MostValuable() {
        return em.createQuery(
                        "SELECT p FROM Pokemon p ORDER BY p.valeurReelle DESC",
                        Pokemon.class)
                .setMaxResults(5)
                .getResultList();
    }
}
