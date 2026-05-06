package com.example;

import jakarta.inject.Inject;
import jakarta.ws.rs.*;
import jakarta.ws.rs.core.MediaType;
import java.util.List;

@Path("/api/administrateurs")
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
public class AdministrateurResource {

    @Inject
    AdministrateurService adminService;

    @GET
    public List<Administrateur> listAll() {
        return adminService.listAll();
    }

    @GET
    @Path("/{id}")
    public Administrateur findById(@PathParam("id") Long id) {
        return adminService.findById(id);
    }

    @POST
    public Administrateur createAdmin(Administrateur adminInput) {
        return adminService.createAdministrateur(adminInput.getNom(), adminInput.getMotDePasse());
    }

    @DELETE
    @Path("/{id}")
    public boolean deleteAdmin(@PathParam("id") Long id) {
        return adminService.deleteAdministrateur(id);
    }
}
