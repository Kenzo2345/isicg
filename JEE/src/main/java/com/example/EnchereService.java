package com.example;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import jakarta.transaction.Transactional;
import java.time.LocalDateTime;
import java.util.List;

@ApplicationScoped
public class EnchereService {

    @PersistenceContext
    EntityManager em;

    public List<Enchere> listAll() {
        return em.createQuery("SELECT e FROM Enchere e", Enchere.class)
                .getResultList();
    }

    public Enchere findById(Long id) {
        return em.find(Enchere.class, id);
    }

    @Transactional
    public Enchere createEnchere(double montant, Long pokemonId, Long utilisateurId) {
        Pokemon pokemon = em.find(Pokemon.class, pokemonId);
        Utilisateur user = em.find(Utilisateur.class, utilisateurId);

        if (pokemon == null || user == null) {
            throw new IllegalArgumentException("Pokemon ou Utilisateur introuvable.");
        }
        // Vérifier si user a assez de limcoins
        if (user.getLimcoins() < montant) {
            throw new IllegalStateException("Pas assez de limcoins pour placer l’enchère.");
        }

        Enchere e = new Enchere(montant, LocalDateTime.now(), pokemon, user);
        em.persist(e);
        return e;
    }

    @Transactional
    public boolean deleteEnchere(Long id) {
        Enchere e = em.find(Enchere.class, id);
        if (e != null) {
            em.remove(e);
            return true;
        }
        return false;
    }

    @Transactional
    public void finaliserEnchere(Long enchereId) {
        Enchere e = em.find(Enchere.class, enchereId);
        if (e != null) {
            Utilisateur user = e.getUtilisateur();
            double montant = e.getMontant();

            if (user.getLimcoins() >= montant) {
                user.setLimcoins(user.getLimcoins() - montant);
            } else {
                // user n'a plus assez -> c'est le second meilleur enchérisseur qui l'emporte (non implémenté ici)
                throw new IllegalStateException("L'utilisateur n'a plus assez de limcoins !");
            }
            // On pourrait mettre un statut "TERMINEE" ou autre
        }
    }
}
