package com.example;
import jakarta.persistence.*;

@Entity
public class Utilisateur {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String nom;
    private double limcoins; // Argent disponible

    // Par exemple pour gérer un mot de passe
    private String motDePasse;

    public Utilisateur() {
    }

    public Utilisateur(String nom, double limcoins, String motDePasse) {
        this.nom = nom;
        this.limcoins = limcoins;
        this.motDePasse = motDePasse;
    }

    public Long getId() {
        return id;
    }

    public String getNom() {
        return nom;
    }

    public void setNom(String nom) {
        this.nom = nom;
    }

    public double getLimcoins() {
        return limcoins;
    }

    public void setLimcoins(double limcoins) {
        this.limcoins = limcoins;
    }

    public String getMotDePasse() {
        return motDePasse;
    }

    public void setMotDePasse(String motDePasse) {
        this.motDePasse = motDePasse;
    }
}