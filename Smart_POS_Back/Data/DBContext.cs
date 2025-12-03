using Microsoft.EntityFrameworkCore;
using Smart_POS_Back.Models;

namespace Smart_POS_Back.Data;

public class AppDbContext : DbContext
{
    // -----------------------------------------------------------------------
    // CORRECCIÓN: El constructor SOLO recibe 'options'.
    // NO agregues 'DbSet' ni otras cosas dentro de los paréntesis del public AppDbContext(...)
    // -----------------------------------------------------------------------
    public AppDbContext(DbContextOptions<AppDbContext> options) : base(options)
    {
    }

    // Las tablas se definen aquí abajo como propiedades:
    public DbSet<Usuario> Usuarios { get; set; }
    public DbSet<Producto> Productos { get; set; }
    public DbSet<Venta> Ventas { get; set; }
    public DbSet<DetalleVenta> DetalleVentas { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);
        // Configuraciones adicionales si fueran necesarias
    }
}