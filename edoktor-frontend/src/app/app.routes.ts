import { Routes } from '@angular/router';

export const routes: Routes = [  {
    path: '',
    children: [
      {
        path: 'homepage',
        loadChildren: () => import('./views/homepage/homepage.module').then(m => m.HomepageModule)
      },
      { path: '**', redirectTo: 'homepage', pathMatch: 'full' }
    ]
  },];
