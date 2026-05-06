package com.example;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import jakarta.transaction.Transactional;
import java.util.List;

@ApplicationScoped
public class UtilisateurService {

    @PersistenceContext
    EntityManager em;

    public List<Utilisateur> listAll() {
        return em.createQuery("SELECT u FROM Utilisateur u", Utilisateur.class)
                .getResultList();
    }

    public Utilisateur findById(Long id) {
        return em.find(Utilisateur.class, id);
    }

    @Transactional
    public Utilisateur createUtilisateur(String nom, String motDePasse) {
        // on initialise à 1000 limcoins
        Utilisateur user = new Utilisateur(nom, 1000.0, motDePasse);
        em.persist(user);
        return user;
    }

    @Transactional
    public boolean deleteUtilisateur(Long id) {
        Utilisateur user = em.find(Utilisateur.class, id);
        if (user != null) {
            em.remove(user);
            return true;
        }
        return false;
    }

    @Transactional
    public Utilisateur updateLimcoins(Long userId, double newAmount) {
        Utilisateur user = em.find(Utilisateur.class, userId);
        if (user != null) {
            user.setLimcoins(newAmount);
        }
        return user;
    }

    // ---------------------------------
    // Top 5 utilisateurs les plus riches
    // ---------------------------------
    public List<Utilisateur> findTop5Richest() {
        return em.createQuery(
                        "SELECT u FROM Utilisateur u ORDER BY u.limcoins DESC",
                        Utilisateur.class)
                .setMaxResults(5)
                .getResultList();
    }
}
