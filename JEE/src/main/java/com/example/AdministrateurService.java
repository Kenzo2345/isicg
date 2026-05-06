package com.example;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import jakarta.transaction.Transactional;
import java.util.List;

@ApplicationScoped
public class AdministrateurService {

    @PersistenceContext
    EntityManager em;

    public List<Administrateur> listAll() {
        return em.createQuery("SELECT a FROM Administrateur a", Administrateur.class)
                .getResultList();
    }

    public Administrateur findById(Long id) {
        return em.find(Administrateur.class, id);
    }

    @Transactional
    public Administrateur createAdministrateur(String nom, String motDePasse) {
        Administrateur admin = new Administrateur(nom, motDePasse);
        em.persist(admin);
        return admin;
    }

    @Transactional
    public boolean deleteAdministrateur(Long id) {

        Administrateur a = em.find(Administrateur.class, id);
        if(a != null) {
            em.remove(a);
            return true;
        }
        return false;

    }
}
