package com.example;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
public class Enchere {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private double montant;
    private LocalDateTime dateEnchere;

    @ManyToOne
    private Pokemon pokemon;

    @ManyToOne
    private Utilisateur utilisateur;

    public Enchere() {
    }

    public Enchere(double montant, LocalDateTime dateEnchere, Pokemon pokemon, Utilisateur utilisateur) {
        this.montant = montant;
        this.dateEnchere = dateEnchere;
        this.pokemon = pokemon;
        this.utilisateur = utilisateur;
    }

    public Long getId() {
        return id;
    }

    public double getMontant() {
        return montant;
    }

    public void setMontant(double montant) {
        this.montant = montant;
    }

    public LocalDateTime getDateEnchere() {
        return dateEnchere;
    }

    public void setDateEnchere(LocalDateTime dateEnchere) {
        this.dateEnchere = dateEnchere;
    }

    public Pokemon getPokemon() {
        return pokemon;
    }

    public void setPokemon(Pokemon pokemon) {
        this.pokemon = pokemon;
    }

    public Utilisateur getUtilisateur() {
        return utilisateur;
    }

    public void setUtilisateur(Utilisateur utilisateur) {
        this.utilisateur = utilisateur;
    }
}