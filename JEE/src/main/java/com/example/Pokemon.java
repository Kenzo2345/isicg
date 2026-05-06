package com.example;
import jakarta.persistence.*;
import java.util.ArrayList;
import java.util.List;

@Entity
public class Pokemon {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String nom;
    private String description;
    private double miseAPrix;
    private double valeurReelle; // Cachée à l'utilisateur

    private String apiSource;

    @OneToMany(mappedBy = "pokemon", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<Enchere> encheres = new ArrayList<>();

    public Pokemon() {
    }

    public Pokemon(String nom, String description, double miseAPrix, double valeurReelle, String apiSource) {
        this.nom = nom;
        this.description = description;
        this.miseAPrix = miseAPrix;
        this.valeurReelle = valeurReelle;
        this.apiSource = apiSource;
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

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public double getMiseAPrix() {
        return miseAPrix;
    }

    public void setMiseAPrix(double miseAPrix) {
        this.miseAPrix = miseAPrix;
    }

    public double getValeurReelle() {
        return valeurReelle;
    }

    public void setValeurReelle(double valeurReelle) {
        this.valeurReelle = valeurReelle;
    }

    public String getApiSource() {
        return apiSource;
    }

    public void setApiSource(String apiSource) {
        this.apiSource = apiSource;
    }

    public List<Enchere> getEncheres() {
        return encheres;
    }

    public void setEncheres(List<Enchere> encheres) {
        this.encheres = encheres;
    }
}